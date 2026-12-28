# r1647 学习轮交接记录

- 轮号：r1647
- 日期：2026-12-27（UTC+8）
- 仓库：luotiandong799-coder/AI-Skills（本地 `/home/user/Doubao/chats/auto-learn/AI-Skills`）
- Commit：`3270e9c30cb77a21ff142d0367bfd3c28c37f656`
- Author: doubao <doubao@local>
Date: Sun Dec 27 15:54:14 2026 +0800
Subject: learn(r1647): WillRogers与PandoraRule与GRIM 3独点
- 改动规模：16 files changed，381 insertions(+)，23 deletions(-)
- 推送：`git push origin main` 仅尝试 1 次，exit 128（`fatal: could not read Username for 'https://github.com': No such device or address`）；无 GitHub 写凭据，按要求停止，不重试、不强推。**待本机实例/WB 并入**。

## 改动文件清单

```
M	"00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
M	"00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
M	engineering/vi-fact-verification/SKILL.md
M	engineering/vi-fact-verification/references/knowledge-base.md
A	"engineering/vi-fact-verification/references/r1647C_GRIM\346\243\200\351\252\214\345\235\207\345\200\274\344\270\215\345\217\257\350\203\275\346\200\247.md"
A	"memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1647_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_VI_WillRogers\347\216\260\350\261\241\344\270\216Weitzman\346\275\230\345\244\232\346\213\211\350\247\204\345\210\231\344\270\216GRIM\346\243\200\351\252\214.md"
M	meta/di-decision-tradeoff/SKILL.md
M	meta/di-decision-tradeoff/references/knowledge-base.md
A	"meta/di-decision-tradeoff/references/r1647B_Weitzman\346\275\230\345\244\232\346\213\211\350\247\204\345\210\231PandoraRule.md"
M	meta/ti-critical-reasoning/SKILL.md
M	meta/ti-critical-reasoning/references/knowledge-base.md
A	"meta/ti-critical-reasoning/references/r1647A_WillRogers\347\216\260\350\261\241StageMigration.md"
M	"module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
M	module-memory/DI/MEMORY.md
M	module-memory/TI/MEMORY.md
M	module-memory/VI/MEMORY.md
```

## 收尾机检

| 检查 | 结果 |
|---|---|
| `python3 _tools/skill_gap_audit.py` | exit 0；126 个 SKILL.md，硬缺口 0，软告警 0 |
| `python3 _tools/module_classify.py --check` | exit 0；13 模块主标签 126 个 / 全库 126 个 SKILL.md |
| `python3 _tools/verify_skill_index.py` | exit 0；三表实时同步、版本准确、8类归档、description 非空、无旧路径，全部通过 |
| `python3 _tools/two_layer_audit.py --staged` | exit 0；扫描 7158 个 md，已拆自洽 2 个，HARD 0 / WARN 0 |
| `git diff --cached --check` | exit 0（提交前无空白错误） |

## 留痕全文

# 2026-12-27 学习轮 r1647：三轮实拉 TI / DI / VI — Will Rogers 现象、Weitzman 潘多拉规则、GRIM 检验

- **轮号**：r1647（TaskID 19235033904642；上一轮最新留痕 r1646，`aa97dbb`→`eb2f8c7` 均同仓；本轮接续 +1）
- **日期**：2026-12-27（UTC+8）
- **模块轮转**：r1645 TI/DI/VI → r1646 EI/RI/MI → 本轮 r1647 **TI / DI / VI**（KI 论文域排除；同日最近一轮未用到该组）
- **仓库**：`luotiandong799-coder/AI-Skills`（本地 `/home/user/Doubao/chats/auto-learn/AI-Skills`）
- **写前 HEAD**：`eb2f8c7`（r1646）；`git pull --ff-only origin main` 已检查，本地领先 16 个提交（待本机/WB 并入 r1642–r1646）
- **写前判重基线**：`r1647_sources/dedup_before.txt`（扫描时点 2026-12-27T15:34:53+08:00）

## 一、判重基线（写前）

- 全库文本文件 **8,036** 个（`git ls-files` 非二进制计数，HEAD `eb2f8c7`）；近 3 日豆包留痕 **73 / 29 / 16 = 118 份**，WB 留痕 **0 / 10 / 0 = 10 份**。
- 双键全库 grep（`git grep -I -i -l -F`，大小写不敏感）：
  - TI：`Will Rogers phenomenon` = **0**；`stage migration` = **0**
  - DI：`Weitzman` = **0**；`Pandora's rule` = **0**
  - VI：`GRIM test` = **0**；`granularity-related inconsistency` = **0**
- 旁查/近似：`Will Rogers` 0；`stage migration survival` 0；`reservation value` 0；`Pandora` 1（旧 r1632 留痕修辞提及，不构成条目）；`GRIM` 11（全为 grimoire/字符串偶合）；`sprite` 3（与统计 SPRITE 无关）；`granularity` 18（通用词）；`38`/`37%` 等最优停止旧条见 §r1537A，不混算。
- 已落地/判非：辛普森悖论（VI r868C）、非折叠性（TI r1645A）、最优停止/秘书问题（DI r1537A）、statcheck（VI r1633B）、Benford（VI r1624A）等均已存在；本轮选与其不同对象的新条目，不重写旧点。

## 二、信源实拉表（逐站 URL / HTTP / 字节 / SHA1 前 12）

### 2.1 网页 / PDF / API（59 次尝试：HTTP 200×34、202×2、203×1、403×9、405×2、000×3、503×8；可用 31 条）

| ID | URL | HTTP | 字节 | SHA1(12) | 判定 |
|---|---|---:|---:|---|---|
| T1 | https://www.nejm.org/doi/full/10.1056/nejm198506203122504 | 403 | 5342 | `9858433126d2` | 失败，弃用 |
| T2 | https://pubmed.ncbi.nlm.nih.gov/4000199/ | 203 | 5590 | `46fda695a280` | 203 验证页，弃用 |
| T3 | https://jamanetwork.com/journals/jamainternalmedicine/article-abstract/414411 | 403 | 5385 | `ee06cbe3e073` | 失败，弃用 |
| T4 | https://jamanetwork.com/journals/jamainternalmedicine/fullarticle/414411 | 403 | 5362 | `b7f9c2c2aba2` | 失败，弃用 |
| T5 | https://pmc.ncbi.nlm.nih.gov/articles/PMC4841163/ | 200 | 167552 | `9e7d868ee4b8` | 可用，已采用 |
| T6 | https://www.ncbi.nlm.nih.gov/books/NBK230937/ | 200 | 20541 | `93e724baeee3` | 200 但 reCAPTCHA 挑战页，弃用 |
| T7 | https://academic.oup.com/jrssig/article/17/1/26/7029515 | 403 | 5288 | `945deea46d0c` | 失败，弃用 |
| T8 | https://academic.oup.com/jnci/article-pdf/97/17/1248/7686510/dji248.pdf | 403 | 5352 | `d83059fcc19e` | 失败，弃用 |
| T9 | https://pmc.ncbi.nlm.nih.gov/articles/PMC2376108/ | 200 | 135516 | `4e720d0123d7` | 可用，已采用 |
| T10 | https://pmc.ncbi.nlm.nih.gov/articles/PMC9789385/ | 200 | 115432 | `272784d6ffa4` | 可用，已采用 |
| T11 | http://pauldickman.com/survival/handouts/33%20-%20The%20Will%20Rogers%20phenomenon.pdf | 200 | 148972 | `b4e6aaa9d4e3` | 200 但扫描 PDF 仅 4 chars，弃用 |
| D1 | https://scholar.harvard.edu/files/weitzman/files/optimalsearchbestalternative.pdf | 403 | 442 | `d4268097fd3d` | 失败，弃用 |
| D2 | http://dspace.mit.edu/bitstream/handle/1721.1/31303/MIT-EL-78-008-05532979.pdf?sequence=1 | 405 | 2117 | `a216e17af386` | 失败，弃用 |
| D3 | https://people.ischool.berkeley.edu/~hal/Papers/sigir/sigir.pdf | 200 | 56285 | `47ee5488bf4e` | 可用，已采用 |
| D4 | https://faculty.wcas.northwestern.edu/wol737/Stat.pdf | 200 | 251228 | `688b5dba5938` | 可用，已采用 |
| D5 | https://www.dpmms.cam.ac.uk/~rrw1/talks/LSEseminar13113.pdf | 200 | 911856 | `2d428855ea9f` | 可用，已采用 |
| D6 | https://hirotosato0127.github.io/Pandora_Slide.pdf | 000 | 0 | `-` | 失败，弃用 |
| D7 | https://arxiv.org/pdf/2612.02097v1 | 200 | 587422 | `e9133314f990` | 可用，已采用 |
| D8 | https://arxiv.org/abs/2612.02097 | 200 | 40052 | `ff57c9ad8bbe` | 可用，已采用 |
| D9 | https://economics.princeton.edu/wp-content/uploads/2021/01/SFA-Fershtman.pdf | 503 | 98 | `9d435e55b549` | 失败，弃用 |
| G1 | https://cran.r-universe.dev/scrutiny/doc/grim.html | 403 | 5296 | `e96c421ab74b` | 失败，弃用 |
| G2 | https://lhdjung.github.io/scrutiny/articles/grim.html | 200 | 44486 | `5327fc24def5` | 可用，已采用 |
| G3 | https://lhdjung.github.io/scrutiny/articles/grimmer.html | 000 | 0 | `-` | 失败，弃用 |
| G4 | https://journals.sagepub.com/doi/abs/10.1177/09593543241311861 | 503 | 91 | `24b9a495b95c` | 失败，弃用 |
| G5 | https://journals.sagepub.com/doi/pdf/10.1177/09593543241311861 | 503 | 91 | `24b9a495b95c` | 失败，弃用 |
| G6 | https://www.science.org/content/article/meet-data-thugs-out-expose-shoddy-and-questionable-research | 403 | 5533 | `48bef4c78740` | 失败，弃用 |
| G7 | https://rdrr.io/cran/scrutiny/man/grim.html | 200 | 42480 | `b9333e1bcc73` | 可用，已采用 |
| G8 | https://seandavi.github.io/scriptorium/concepts/knowledge/critique-techniques/statistical-inconsistency/ | 503 | 91 | `24b9a495b95c` | 失败，弃用 |
| G9 | https://journals.sagepub.com/doi/10.1177/1948550616673876 | 503 | 91 | `24b9a495b95c` | 失败，弃用 |
| G10 | https://journals.sagepub.com/toc/sppa/8/4 | 503 | 91 | `24b9a495b95c` | 失败，弃用 |
| G11 | https://web.stanford.edu/class/archive/cs/cs193v/cs193v.1272/lectures/15/Lecture%20Slides.pdf | 503 | 98 | `9d435e55b549` | 失败，弃用 |
| G12 | https://handwiki.org/wiki/GRIM%20test | 200 | 44908 | `8832e475a429` | 可用，已采用 |
| G13 | https://www.grimtest.com/ | 000 | 0 | `-` | 失败，弃用 |
| G14 | https://raw.githubusercontent.com/lhdjung/scrutiny/main/README.md | 200 | 8005 | `8f0dc4b08378` | 可用，已采用 |
| G15 | https://github.com/lhdjung/scrutiny | 200 | 330231 | `0ec6d759a261` | 可用，已采用 |
| T12 | https://ora.ox.ac.uk/objects/uuid:2a24e421-1fb7-4776-aa6a-eae418354883/download_file?safe_filename=Cancer_statistics_-_final_submitted.pdf&type_of_work=Journal+article | 200 | 354466 | `916f6f0c7758` | 可用，已采用 |
| T13 | https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=4000199&retmode=xml | 200 | 4901 | `bfbb6e355b80` | 可用，已采用 |
| T14 | https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=16145045&retmode=xml | 200 | 8743 | `96fe7df6b111` | 可用，已采用 |
| T15 | https://api.openalex.org/works/https://doi.org/10.1056/NEJM198506203122504 | 200 | 17563 | `f5223dd6f694` | 可用，已采用 |
| T16 | https://api.openalex.org/works/https://doi.org/10.1093/jnci/dji248 | 200 | 24923 | `d2ec72634e48` | 可用，已采用 |
| T17 | https://api.crossref.org/works/10.1056/NEJM198506203122504 | 200 | 4670 | `58a9d6a223f4` | 可用，已采用 |
| T18 | https://api.crossref.org/works/10.1093/jnci/dji248 | 200 | 9071 | `e572387faa9f` | 可用，已采用 |
| T19 | https://scispace.com/pdf/stage-migration-and-grade-inflation-in-prostate-cancer-will-2gimu02gi7.pdf | 202 | 0 | `da39a3ee5e6b` | 202 空壳，弃用 |
| T20 | https://www.auajournals.org/doi/abs/10.1016/j.juro.2007.08.125 | 403 | 5366 | `b29465a9d0dc` | 失败，弃用 |
| D10 | https://dspace.mit.edu/bitstream/handle/1721.1/63930/optimalsearchfor00weit.pdf?sequence=1 | 405 | 2117 | `1b1461a63b2f` | 失败，弃用 |
| D11 | https://people.ischool.berkeley.edu/~hal/Talks/sigir.pdf | 200 | 3415808 | `752ed71df673` | 可用，已采用 |
| D12 | https://mark.hkust.edu.hk/files/staff/Jun_Kim/Junkim-MS-Nov-2010.pdf | 200 | 445567 | `4a1051646cbe` | 可用，已采用 |
| D13 | https://infoshako.sk.tsukuba.ac.jp/~databank/pdf/444.pdf | 200 | 601270 | `e540f1042786` | 200 但扫描 PDF 仅 21 chars，弃用 |
| D14 | https://www.mdc.e.u-tokyo.ac.jp/wp/wp-content/uploads/2023/01/special-lecture-1.pdf | 200 | 597720 | `385d3ffb970f` | 可用，已采用 |
| G16 | https://cran.r-project.org/web/packages/scrutiny/vignettes/grim.html | 200 | 62550 | `3ff73bae513c` | 可用，已采用 |
| G17 | https://cran.r-project.org/web/packages/scrutiny/scrutiny.pdf | 200 | 380634 | `130236c52532` | 可用，已采用 |
| G18 | https://lhdjung.github.io/scrutiny/articles/grimmer.html | 503 | 91 | `24b9a495b95c` | 失败，弃用 |
| G19 | https://api.openalex.org/works/https://doi.org/10.1177/1948550616673876 | 200 | 16416 | `a7bc60ca932f` | 可用，已采用 |
| G20 | https://api.crossref.org/works/10.1177/1948550616673876 | 200 | 4681 | `6f9e613fd9c9` | 可用，已采用 |
| G21 | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1177/1948550616673876?fields=title,abstract,year,authors,venue,externalIds | 200 | 1787 | `1c87ab238805` | 可用，已采用 |
| G22 | https://www.semanticscholar.org/paper/The-GRIM-Test-Brown-Heathers/365ba5c230f412249aad5dadc98375405b846681 | 202 | 0 | `da39a3ee5e6b` | 202 空壳，弃用 |
| G23 | https://api.openalex.org/works/https://doi.org/10.1177/09593543241311861 | 200 | 16614 | `6908fe4962df` | 可用，已采用 |
| G24 | https://api.crossref.org/works/10.1177/09593543241311861 | 200 | 21091 | `c80567c0ede4` | 可用，已采用 |
| G25 | https://raw.githubusercontent.com/LiefEsbenshade/autoGrim/main/README.md | 200 | 2571 | `713745eabd32` | 可用，已采用 |

**判定汇总**：HTTP 200 中 T6（reCAPTCHA）、T11（扫描件 4 chars）、D13（扫描件 21 chars）不可用；其余 31 条 200 正文/PDF/API 均可读并已采用。202×2、203×1、403×9、405×2、000×3、503×8 未硬重试，均弃用（失败清单与原因见上表）。另：D1 Weitzman 1979 原文 Harvard 镜像 403、D2/D10 MIT DSpace 405，规则公式由 D4/D5/D7 交叉核对；T1/T3/T4/T7/T8 为出版商 403，改用 PubMed XML + PMC + ORA PDF。

### 2.2 GitHub Search（17 条查询，HTTP 200×17）

| 模块 | 查询 | 总仓数 | HTTP | 字节 | SHA1(12) | 判读 |
|---|---|---:|---:|---:|---|---|
| TI | Will Rogers phenomenon | 0 | 200 | 55 | `119407a3b745` | 0 仓 |
| TI | stage migration | 306 | 200 | 366050 | `6f05d5972d6d` | 306 仓多为软件发布阶段噪声，不采用 |
| TI | stage migration cancer | 2 | 200 | 13135 | `c63db72539b4` | 2 仓均 ★0；`dxsbiostatistics-design/Averted-deaths-calculation`、`ayrtonbangolo0-dev/seer-young-breast-equity` |
| DI | pandora's rule | 2 | 200 | 11637 | `e99d5e91d656` | 2 仓为卡牌/治理，不相关 |
| DI | weitzman search | 0 | 200 | 55 | `119407a3b745` | 0 仓 |
| DI | pandora box search | 0 | 200 | 55 | `119407a3b745` | 0 仓 |
| VI | grim test | 173 | 200 | 54257 | `2cb693f0e4fd` | 173 仓多为 grimoire/game 噪声，不采用 |
| VI | granularity-related inconsistency of means | 1 | 200 | 5404 | `5ed8c7544052` | 1 仓 `LiefEsbenshade/autoGrim` ★0（LLM 抽取 + GRIM） |
| VI | sprite grim psychology | 0 | 200 | 55 | `119407a3b745` | 0 仓 |
| TI | Will Rogers survival | 0 | 200 | 55 | `119407a3b745` | 0 仓 |
| TI | stage migration oncology | 0 | 200 | 55 | `119407a3b745` | 0 仓 |
| DI | pandora box problem | 11 | 200 | 62321 | `e88817b55f59` | 11 仓；`n99joon/Pandora_Box_RL` ★1（DQN/SARSA 基准） |
| DI | reservation price search | 174 | 200 | 90266 | `8699deea83a5` | 174 仓为房价/机票检索噪声，不采用 |
| DI | pandora box algorithm | 0 | 200 | 55 | `119407a3b745` | 0 仓 |
| VI | scrutiny grim | 0 | 200 | 55 | `119407a3b745` | 0 仓 |
| VI | grimmer test | 29 | 200 | 53610 | `0fa5777be61d` | 29 仓多为 Grim Dawn/游戏噪声，不采用 |
| VI | pysprite | 12 | 200 | 53404 | `340262f55685` | 12 仓；`QuentinAndre/pysprite` ★7 MIT（SPRITE 重实现） |

### 2.3 GitHub 同类仓库 README 补拉（6 次：200×5、404×1；4 个唯一仓）

| 仓库 | README | HTTP | 字节 | SHA1(12) | 说明 |
|---|---|---:|---:|---|---|
| `GH1` | https://raw.githubusercontent.com/dxsbiostatistics-design/Averted-deaths-calculation/main/README.md | 200 | 765 | `ddef96f8714f` | # R code for stage-migration meta-analysis and averted-death modelling |
| `GH1m` | https://raw.githubusercontent.com/dxsbiostatistics-design/Averted-deaths-calculation/master/README.md | 200 | 765 | `ddef96f8714f` | # R code for stage-migration meta-analysis and averted-death modelling |
| `GH2` | https://raw.githubusercontent.com/ayrtonbangolo0-dev/seer-young-breast-equity/main/README.md | 200 | 4339 | `a7d72d567a67` | # Post-pandemic stage shift and racial/ethnic gaps in treatment respon |
| `GH3` | https://raw.githubusercontent.com/n99joon/Pandora_Box_RL/main/README.md | 200 | 346 | `37d46de2e172` | # Pandora_Box_RL Solving the Independent and Correlated Pandora's Box  |
| `GH4` | https://raw.githubusercontent.com/QuentinAndre/pysprite/master/README.md | 200 | 9652 | `233d3710e592` | pysprite: A Python 3 Re-Implementation of Heathers et al. 'Sample Para |
| `GH4m` | https://raw.githubusercontent.com/QuentinAndre/pysprite/main/README.md | 404 | 14 | `78fb38f212fa` | 404: Not Found |

## 三、深挖来源与证据（本轮采用 31 条网页/PDF/API + 4 个仓库 README）

### TI · Will Rogers 现象 / Stage Migration

- **原始论文 T13（Feinstein, Sosin & Wells 1985, NEJM 312(25):1604–1608；PMID 4000199）**：1977 年治疗肺队列的总 6 个月生存率、以及三个 TNM 主分期各自的 6 个月生存率，均高于 1953–1964 年队列；1977 队列用了更多新影像检查。把 1977 数据按不受影像技术影响的“症状分期”重算，两队列生存相近，说明 TNM 分期内改善可来自 stage migration。
- **T12（Oxford ORA *Cancer statistics: a survival guide* PDF）**：Feinstein 肺癌小例——原 I–II 期 67 人 76%（42 人未迁移 84%、25 人迁移 56%），原 III 期 64 人 36%；迁移者 25 人进 III 期后，新 I–II 期 42 人 84%、新 III 期 89 人 42%，两组都升而总数/总生存几乎不变。
- **T14（Albertsen et al. 2005, JNCI 97(17):1248–1253；PMID 16145045）**：1,858 名 ≤75 岁前列腺癌；2002–2004 年病理盲法重读旧片，Gleason 均分 5.95→6.8（差 0.85，95%CI 0.79–0.91，P<.001）；按当代标准标准化死亡率 1.50 vs 2.08/100 人年（表面低 28%），但总体结局未变，各 Gleason 分层均“改善”。
- **T9（PMC2376108，Br J Cancer 2002;87:171–174）**：Verona 230 例胃癌；忽略第二、三层淋巴结时 22/230（9.6%）降期；按旧 TNM 87 分类 90/230（39.1%）迁移；新 pN 分类缩小迁移。
- **T10（PMC9789385，NCDB 2004–2016）**：19,939 名 pN0 膀胱尿路癌；最高 vs 最低淋巴结检出分位（≥26 vs ≤5 枚）调整后死亡风险低 34%；作者提醒“治疗性淋巴结产出”混杂 Will Rogers 效应。
- **T5（PMC4841163）**：更灵敏影像可“spuriously increase stage-specific survival”；应把 stage migration 列为生存率变化的竞争解释。

### DI · Weitzman 潘多拉规则 Pandora's Rule

- **D4（Olszewski & Weber 2015, *A More General Pandora Rule?*）**：给出保留价 `x_i† = inf{ y : y ≥ −c_i + E[max(y, X_i)] }`（等价于 `c_i = E[(X_i−r_i)^+]`）与 Pandora's rule：按 `x_i†` 降序开盒，遇到奖品 `≥` 所有未开盒 `x_i†` 即停；并证明若效用依赖所有已发现奖品，要对所有参数都存在最优一般化规则，问题须能化归 Weitzman 形式。
- **D5（Weber & Olszewski 2013, LSE slides）**：单一公式 `x*_i = inf{ y : c_i ≥ E[max{x_i−y,0}] }`；清晰讲述 why reserve price is not expected value。
- **D7（Choi 2026, arXiv:2612.02097v1）**：完整证明 Pandora's rule（独立奖品、成本 `c_i>0`、可召回、无折现、取最佳或 0）；bundle search 中 gross substitutes 是“统一可索引”的**必要但非充分**条件；广义规则将上行（保留价）与机会成本（替换阈值）分离，优先级可在信念不变时反转。D8 为 arXiv 摘要页。
- **D3（Varian 1999, *Economics and Search*）**：Box S 必得 6、Box R 50/50 得 10/0；S 的期望值（6）高于 R（5），但因 R 有 option value（可先开后决定是否继续），可能先开 R。用 D4 公式在 c=1、可召回时：r_S=5、r_R=8，先 R 净期望 6.5 > 先 S 的 6.0。
- **D11 / D12 / D14**：Varian 讲义、Kim et al. 2010（消费者最多只搜约 10–15 个选项）、UTokyo 拍卖讲义，说明其在信息检索、消费者搜索与拍卖中的应用；不作为疗效证据。

### VI · GRIM 检验

- **G19 / G21（Brown & Heathers 2017, SPPS 8(4):363–369；DOI 10.1177/1948550616673876）摘要**：260 篇近期实证心理学期刊文章，71 篇可做 GRIM；36 篇至少 1 个不一致均值，16 篇（>20%）多个；向 21 篇索取数据，9 篇回应；9 篇都确认至少 1 处报告错误，3 篇需要大范围更正。
- **G2 / G7 / G16（scrutiny vignette、rdrr、CRAN vignette）**：GRIM 对整数/百分比均值做可约性复算；`n`、`digits_x`、`items_averaged` 均无默认；默认 `rounding="up_or_down"` 同时接受 tie 上下舍入，故默认失败=所有常见舍入都不一致；百分比转 3 位小数后更敏感；`5.27,n=43,k=1,d=2` 为 FALSE；`flying_pigs1,n=28` 中 8.97/7.26/9.26 为 FALSE，2.61/3.64/10.46/7.39 为 TRUE；连续数据一律 TRUE（无检验力）。
- **G17（scrutiny CRAN 手册 PDF）**：包内工具含 GRIM、GRIMMER、DEBIT、SPRITE 等；给出 `grim_map()`、`debit_map()` 等接口与参数（`formula`, `threshold`, `sd_meaning`）。
- **G12（HandWiki 二手条目）**：GRIM 适用小样本整数计分；Wansink 自助披萨文例中 GRIM 命中不可能均值，原始数据进一步显示 n 写错/数值算错（仅作二手指引，未当原文）。
- **G14 / G15（`lhdjung/scrutiny` ★11 MIT）**、**G25（`LiefEsbenshade/autoGrim`）**、**GH4（`QuentinAndre/pysprite` ★7 MIT）**：有 R/Python 实现与 LLM 抽取自动化，但 GitHub 检索未见“一步到位”的论文造假判定器；GRIM 命中只能作核查线索。

### GitHub 找同类结论（所有学习的根本）

- **TI**：`Will Rogers phenomenon`/`Will Rogers survival`/`stage migration oncology` 均 0 仓；`stage migration cancer` 仅 2 个 ★0 研究代码仓（Averted-deaths、SEER breast equity）；`stage migration` 306 仓为软件发布阶段噪声。无通用教学/核查实现。
- **DI**：`weitzman search`/`pandora box search`/`pandora box algorithm` 0 仓；`Pandora's rule` 2 仓为卡牌/治理不相关；`pandora box problem` 11 仓，最高 ★1 的 `n99joon/Pandora_Box_RL` 用 DQN/Deep SARSA 做基准；无成熟通用 Pandora rule 库。
- **VI**：`granularity-related inconsistency of means` 1 仓 `autoGrim`（★0，LLM 抽取实验）；`grim test` 173 仓多为 grimoire/游戏噪声；`pysprite` 12 仓中 `QuentinAndre/pysprite` ★7 MIT；`lhdjung/scrutiny` ★11 MIT（通过网页检索定位并抓 README 与仓库页）；无权威“造假认定”工具，只有统计一致性初筛。

## 四、本轮独点（3 模块 × 各 1 条，双键均 0 命中）

1. **TI · r1647A · Will Rogers 现象 / Stage Migration**：诊断/分级/分类标准改变把预后介于两组间的迁移者从好组划入相邻差组，导致**相邻两组组内率同时改善而总体率可不变**；判据=跨版本比较组内率先查分类定义/迁移矩阵，改用固定标准重分期/总体率/不变终点；与辛普森悖论、lead-time/length-time bias 分开。可用判据：固定标准重分期、迁移矩阵、总体率、症状分期/总体死亡率；提升层=模型（因果推理）+ 工作流（跨版本指标审计）；触发词=Will Rogers phenomenon、stage migration、分期迁移、分级迁移。来源：T12/T13/T14/T5/T9/T10。落地 `meta/ti-critical-reasoning` v2.29.0。
2. **DI · r1647B · Weitzman 潘多拉规则（Pandora's Rule）**：保留价 `r_i` 解 `c_i=E[(X_i−r_i)^+]`；按 `r_i` 降序开盒，当前最佳 `τ ≥ 剩余最高 r_i` 即停，取已见最佳；不是按期望值排序，风险/分散度（option value）可让低期望高波动者先查；两盒算例 c=1：r_S=5、r_R=8，先 R 净期望 6.5>先 S 6.0。前提=独立奖品、可召回、无折现、单奖品、风险中性；组合/相关/多奖品不硬套（D4/D7）。可用判据=逐步解 r_i、按保留价排序、停时与总成本对比、两盒 sanity check；提升层=模型+工作流+可复用 Skill；触发词=Pandora's rule、Weitzman rule、reservation price、保留价、序贯搜索。来源：D3/D4/D5/D7/D8/D11/D12/D14。落地 `meta/di-decision-tradeoff` v1.60.0。
3. **VI · r1647C · GRIM 检验**：整数数据均值必为 `m/(n·k)`；若报告 `x` 有 d 位小数而无任何 m 使 `round(m/(n·k),d)=x`，则 GRIM-inconsistent；需显式 n、digits_x、items_averaged，默认接受 tie 上下舍入；百分比更敏感。Brown & Heathers 2017：71 篇可测中 36 篇≥1 个不一致均值、16 篇多个，9 篇回应数据均确认至少一处报告错误（3 篇大改）。判据=先确认整数/百分比→抄全参数→`scrutiny::grim` 或候选 m±1 复算→仅报“需核实报告错误”，不指控造假；一致≠真实、连续数据无效；提升层=工具+工作流+可复用 Skill；触发词=GRIM test、granularity-related inconsistency、不可能均值。来源：G2/G7/G12/G14/G15/G16/G17/G19/G20/G21/G23/G24/G25/GH4。落地 `engineering/vi-fact-verification` v1.91.0。

## 五、收尾机检（commit 前）

| 检查 | 命令 | 退出码 | 结果 |
|---|---|---:|---|
| 技能缺口审计 | `python3 _tools/skill_gap_audit.py` | 0 | 126 个 SKILL.md；硬缺口 0 / 软告警 0；frontmatter/name/description/本地引用/重复标题/KB 同步通过 |
| 十三模块分类 | `python3 _tools/module_classify.py --check` | 0 | 十三模块主标签 126 个 / 全库 126 个 SKILL.md |
| 技能索引 | `python3 _tools/verify_skill_index.py` | 0 | 三表实时同步、版本准确、8 类归档、description 非空、无旧路径；全部通过 |
| 两层索引审计（staged） | `python3 _tools/two_layer_audit.py --staged` | 0 | 扫描 7158 个 md · 已拆自洽 2 个 · HARD 0 · WARN 0 |
| 空白错误检查 | `git diff --cached --check` | 0 | 通过 |

- 新条目版本：`meta/ti-critical-reasoning` 2.28.0 → **2.29.0**；`meta/di-decision-tradeoff` 1.59.0 → **1.60.0**；`engineering/vi-fact-verification` 1.90.0 → **1.91.0**。
- SKILL.md 行数：TI **500**（加 5 行路由、删 3 空行，无旧正文丢失）；DI **367**；VI **500**（加 5 行路由、删 4 空行，无旧正文丢失）。
- 写前 6 个双键均 0 命中（见 §一）；写后仅本轮新增文件包含这些键，不构成旧库重复。
- 精确暂存：仅 `git add` 本轮 16 个改动/新增文件（不 `git add -A`）；commit 使用 `user.name=doubao`、`user.email=doubao@local`，message `learn(r1647): WillRogers与PandoraRule与GRIM 3独点`。
- 推送：`git push origin main` 按纪律只试 1 次；若失败即停、不重试、不强推，`r1647.patch` 与 `r1647_record.md` 待本机实例/WB 并入（执行结果以最终交付为准）。


## git format-patch -1 --stdout

```diff
From 3270e9c30cb77a21ff142d0367bfd3c28c37f656 Mon Sep 17 00:00:00 2001
From: doubao <doubao@local>
Date: Sun, 27 Dec 2026 15:54:14 +0800
Subject: [PATCH] =?UTF-8?q?learn(r1647):=20WillRogers=E4=B8=8EPandoraRule?=
 =?UTF-8?q?=E4=B8=8EGRIM=203=E7=8B=AC=E7=82=B9?=
MIME-Version: 1.0
Content-Type: text/plain; charset=UTF-8
Content-Transfer-Encoding: 8bit

---
 ...11\346\226\271\347\272\252\345\276\213.md" |   6 +-
 ...\346\234\211AI\345\205\245\345\217\243.md" |  10 +-
 engineering/vi-fact-verification/SKILL.md     |  13 +-
 .../references/knowledge-base.md              |   2 +
 ...15\345\217\257\350\203\275\346\200\247.md" |  55 ++++++
 ...44\270\216GRIM\346\243\200\351\252\214.md" | 174 ++++++++++++++++++
 meta/di-decision-tradeoff/SKILL.md            |   8 +-
 .../references/knowledge-base.md              |   2 +
 ...211\350\247\204\345\210\231PandoraRule.md" |  52 ++++++
 meta/ti-critical-reasoning/SKILL.md           |  12 +-
 .../references/knowledge-base.md              |   2 +
 ...\347\216\260\350\261\241StageMigration.md" |  53 ++++++
 ...06\347\261\273\346\200\273\350\241\250.md" |   6 +-
 module-memory/DI/MEMORY.md                    |   3 +
 module-memory/TI/MEMORY.md                    |   3 +
 module-memory/VI/MEMORY.md                    |   3 +
 16 files changed, 381 insertions(+), 23 deletions(-)
 create mode 100644 "engineering/vi-fact-verification/references/r1647C_GRIM\346\243\200\351\252\214\345\235\207\345\200\274\344\270\215\345\217\257\350\203\275\346\200\247.md"
 create mode 100644 "memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1647_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_VI_WillRogers\347\216\260\350\261\241\344\270\216Weitzman\346\275\230\345\244\232\346\213\211\350\247\204\345\210\231\344\270\216GRIM\346\243\200\351\252\214.md"
 create mode 100644 "meta/di-decision-tradeoff/references/r1647B_Weitzman\346\275\230\345\244\232\346\213\211\350\247\204\345\210\231PandoraRule.md"
 create mode 100644 "meta/ti-critical-reasoning/references/r1647A_WillRogers\347\216\260\350\261\241StageMigration.md"

diff --git "a/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md" "b/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
index 537982a..3315cc9 100644
--- "a/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
+++ "b/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
@@ -135,7 +135,7 @@
 | 2.8.0 | `engineering/multimodal-intelligence/SKILL.md` |
 | 1.28.0 | `engineering/pi-perception/SKILL.md` |
 | 1.3.1 | `engineering/to-tickets/SKILL.md` |
-| 1.90.0 | `engineering/vi-fact-verification/SKILL.md` |
+| 1.91.0 | `engineering/vi-fact-verification/SKILL.md` |
 | 1.287.11 | `engineering/wb-agent-evaluation/SKILL.md` |
 | 1.17.18 | `engineering/wb-agent-native-cli/SKILL.md` |
 | 2.607.4 | `engineering/wb-artifact-verification/SKILL.md` |
@@ -159,7 +159,7 @@
 | 1.19.2 | `engineering/wb-workspace-architecture/SKILL.md` |
 | 1.23.4 | `engineering/wb-xlsx-delivery/SKILL.md` |
 | 2.46.0 | `meta/agent-evolution/SKILL.md` |
-| 1.59.0 | `meta/di-decision-tradeoff/SKILL.md` |
+| 1.60.0 | `meta/di-decision-tradeoff/SKILL.md` |
 | 1.0.9 | `meta/doc-for-agents/SKILL.md` |
 | 1.22.13 | `meta/knowledge-governance/SKILL.md` |
 | 1.20.0 | `meta/mi-memory/SKILL.md` |
@@ -170,7 +170,7 @@
 | 1.0.0 | `meta/shendeng-psychology/SKILL.md` |
 | 1.15.18 | `meta/skill-hardline-and-curator/SKILL.md` |
 | 1.0.0 | `meta/thinking-model-router/SKILL.md` |
-| 2.28.0 | `meta/ti-critical-reasoning/SKILL.md` |
+| 2.29.0 | `meta/ti-critical-reasoning/SKILL.md` |
 | 1.1.0 | `media/image-processor/SKILL.md` |
 | 1.0.1 | `media/image-to-editable-pptx/SKILL.md` |
 | 1.11.0 | `media/pi-audio/SKILL.md` |
diff --git "a/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md" "b/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
index fac9e99..f387adf 100644
--- "a/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
+++ "b/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
@@ -49,9 +49,9 @@
 | --- | --- | --- | --- |
 | `agent/` | 4 | 跨 agent 协作 / 拷问 / 提示词库 / 输入原则 | `agent/agent-guild` 1.215.19 · `agent/ai-input-enhancement` 1.6.0 · `agent/grill-me` 1.6.1 · `agent/prompt-library-40` 1.0.0 |
 | `defaults/` | 6 | 默认长期开启 / 上下文与存储审计 / 事件工作流 | `defaults/ci-context` 2.32.0 · `defaults/wb-context-compressor` 4.111.3 · `defaults/wb-flow-automation` 1.32.18 · `defaults/wb-max-token-saver` 1.237.5 · `defaults/wb-ponytail` 1.118.3 · `defaults/wb-storage-audit` 1.17.44 |
-| `engineering/` | 33 | 工程方法（调试 / 规格 / 验证 / 评审门 / 发布 / 技能工程 / QA / 教学 / 蒸馏 / 架构 / 工单） | `engineering/agent-capability-assembly` 1.48.26 · `engineering/agent-event-wiring` 1.18.37 · `engineering/data-insight-analysis` 1.2.5 · `engineering/distill-cat` 2.2.1 · `engineering/ei-reliability` 3.98.0 · `engineering/execution-intelligence` 1.12.0 · `engineering/improve-codebase-architecture` 1.12.2 · `engineering/multimodal-intelligence` 2.8.0 · `engineering/pi-perception` 1.28.0 · `engineering/to-tickets` 1.3.1 · `engineering/vi-fact-verification` 1.90.0 · `engineering/wb-agent-evaluation` 1.287.11 · `engineering/wb-agent-native-cli` 1.17.18 · `engineering/wb-artifact-verification` 2.607.4 · `engineering/wb-code-review` 1.17.8 · `engineering/wb-debug-loop` 1.471.16 · `engineering/wb-doc-file-intel` 1.24.6 · `engineering/wb-execute-discipline` 1.562.16 · `engineering/wb-harness-audit` 1.28.2 · `engineering/wb-instruction-prior` 1.15.9 · `engineering/wb-job-search` 1.4.1 · `engineering/wb-questionnaire` 1.0.0 · `engineering/wb-release-maintain` 1.225.7 · `engineering/wb-review-gate` 1.4.54 · `engineering/wb-skill-authoring` 1.544.1 · `engineering/wb-skill-sync` 1.1.23 · `engineering/wb-spec-driven` 1.178.4 · `engineering/wb-subagent-delegation` 2.85.9 · `engineering/wb-tdd` 1.6.8 · `engineering/wb-teaching` 1.6.0 · `engineering/wb-ui-visual-qa` 1.41.6 · `engineering/wb-workspace-architecture` 1.19.2 · `engineering/wb-xlsx-delivery` 1.23.4 |
+| `engineering/` | 33 | 工程方法（调试 / 规格 / 验证 / 评审门 / 发布 / 技能工程 / QA / 教学 / 蒸馏 / 架构 / 工单） | `engineering/agent-capability-assembly` 1.48.26 · `engineering/agent-event-wiring` 1.18.37 · `engineering/data-insight-analysis` 1.2.5 · `engineering/distill-cat` 2.2.1 · `engineering/ei-reliability` 3.98.0 · `engineering/execution-intelligence` 1.12.0 · `engineering/improve-codebase-architecture` 1.12.2 · `engineering/multimodal-intelligence` 2.8.0 · `engineering/pi-perception` 1.28.0 · `engineering/to-tickets` 1.3.1 · `engineering/vi-fact-verification` 1.91.0 · `engineering/wb-agent-evaluation` 1.287.11 · `engineering/wb-agent-native-cli` 1.17.18 · `engineering/wb-artifact-verification` 2.607.4 · `engineering/wb-code-review` 1.17.8 · `engineering/wb-debug-loop` 1.471.16 · `engineering/wb-doc-file-intel` 1.24.6 · `engineering/wb-execute-discipline` 1.562.16 · `engineering/wb-harness-audit` 1.28.2 · `engineering/wb-instruction-prior` 1.15.9 · `engineering/wb-job-search` 1.4.1 · `engineering/wb-questionnaire` 1.0.0 · `engineering/wb-release-maintain` 1.225.7 · `engineering/wb-review-gate` 1.4.54 · `engineering/wb-skill-authoring` 1.544.1 · `engineering/wb-skill-sync` 1.1.23 · `engineering/wb-spec-driven` 1.178.4 · `engineering/wb-subagent-delegation` 2.85.9 · `engineering/wb-tdd` 1.6.8 · `engineering/wb-teaching` 1.6.0 · `engineering/wb-ui-visual-qa` 1.41.6 · `engineering/wb-workspace-architecture` 1.19.2 · `engineering/wb-xlsx-delivery` 1.23.4 |
 | `media/` | 9 | 图像 / 音视频 / 生图 / 取证 / 科研绘图 / 可编辑 PPT 与 Visio | `media/image-processor` 1.1.0 · `media/image-to-editable-pptx` 1.0.1 · `media/pi-audio` 1.11.0 · `media/rg-ffmpeg-tools` 1.9.1 · `media/scientific-figure-plotting` 1.2.0 · `media/visio-image-rebuilder` 1.2.0 · `media/wb-media-forensics` 1.6.1 · `media/wb-ppt-production` 1.22.2 · `media/wb-visual-gen` 1.50.1 |
-| `meta/` | 13 | 仓库元信息 / 治理 / 进化 / 推理 / 决策 / 预测 / 心理洞察 | `meta/agent-evolution` 2.46.0 · `meta/di-decision-tradeoff` 1.59.0 · `meta/doc-for-agents` 1.0.9 · `meta/knowledge-governance` 1.22.13 · `meta/mi-memory` 1.20.0 · `meta/pdi-forecasting` 1.83.0 · `meta/personal-ai-employees` 1.21.8 · `meta/personal-ai-os` 3.5.2 · `meta/ri-retrospective` 2.72.0 · `meta/shendeng-psychology` 1.0.0 · `meta/skill-hardline-and-curator` 1.15.18 · `meta/thinking-model-router` 1.0.0 · `meta/ti-critical-reasoning` 2.28.0 |
+| `meta/` | 13 | 仓库元信息 / 治理 / 进化 / 推理 / 决策 / 预测 / 心理洞察 | `meta/agent-evolution` 2.46.0 · `meta/di-decision-tradeoff` 1.60.0 · `meta/doc-for-agents` 1.0.9 · `meta/knowledge-governance` 1.22.13 · `meta/mi-memory` 1.20.0 · `meta/pdi-forecasting` 1.83.0 · `meta/personal-ai-employees` 1.21.8 · `meta/personal-ai-os` 3.5.2 · `meta/ri-retrospective` 2.72.0 · `meta/shendeng-psychology` 1.0.0 · `meta/skill-hardline-and-curator` 1.15.18 · `meta/thinking-model-router` 1.0.0 · `meta/ti-critical-reasoning` 2.29.0 |
 | `research/` | 12 | 调研 / 平台检索 / 知网全流程 / 单篇精读 / 知识图谱 / 实验设计 | `research/agent-reach` 1.6.3 · `research/bailian-mcp` 1.1.1 · `research/citation-fabrication-guard` 1.1.2 · `research/cnki-researcher` 2.0.0 · `research/ki-knowledge-graph` 1.1.7 · `research/last30days-cn` 3.4.0-cn · `research/local-semantic-search` 1.15.2 · `research/paper-close-reading` 1.0.0 · `research/user-centric-research` 1.0.1 · `research/wb-experiment-design` 1.7.4 · `research/wb-hv-research` 1.0.0 · `research/web-scrape` 1.1.13 |
 | `system/` | 32 | 系统 / 文件 / GitHub / 浏览器与 Windows 自动化 / 微信通道 / 安全治理 | `system/automation-delivery-contract` 1.40.34 · `system/browser-automation` 2.9.10 · `system/bsk-drive-logged-in-browser` 1.4.0 · `system/computer-use-windows` 1.2.2 · `system/credential-scoping` 1.23.53 · `system/edge-pwa-shortcut` 1.0.0 · `system/file-semantic-filing` 1.0.2 · `system/gateway-hardening` 1.18.43 · `system/git-repo-recovery` 1.2.3 · `system/github` 1.0.0 · `system/github-ssh-over-443` 1.2.1 · `system/harness-decision-reuse` 1.7.7 · `system/local-file-dedup` 1.2.0 · `system/mcp-builder` 1.92.5 · `system/plugin-market-triage` 1.18.18 · `system/powershell-windows-cli` 1.3.0 · `system/prompt-surface` 1.5.47 · `system/remote-desktop-access` 1.1.1 · `system/remote-exec-world` 1.10.28 · `system/rule-gate-authoring` 1.23.34 · `system/session-context-audit` 1.23.5 · `system/si-safety` 1.68.6 · `system/skills-security-check` 1.0.3 · `system/smart-message-autoreply` 1.10.8 · `system/wb-tool-governance` 1.23.25 · `system/wechat-desktop-claw-automatic-control` 1.1.2 · `system/win-native-app-automation` 1.3.2 · `system/windows-agent-workstation` 1.2.3 · `system/windows-automation` 1.1.0 · `system/windows-migrate-to-d-via-junction` 1.0.0 · `system/windows-ops-experience` 1.0.2 · `system/workbuddy-claw-wechat-send` 1.0.1 |
 | `writing/` | 17 | 写作 / 文档 / 去 AI 味 / 简历 / 采购 / 合同 / 供应链本科论文 | `writing/academic-deai-polish` 2.3.0 · `writing/academic-humanizer-zh` 1.0.1 · `writing/aigc-reduce` 1.0.3 · `writing/caigou-procurement` 2.15.2 · `writing/cangjie-skill` 2.5.4 · `writing/career-ops-resume` 1.0.0 · `writing/contract-clause-review` 1.0.0 · `writing/defensive-writing-audit` 1.1.1 · `writing/humanizer-zh` 1.7.0 · `writing/resume-ai-help` 2.1.0 · `writing/supply-chain-thesis-master` 1.8.0 · `writing/thesis-logic` 2.0.0 · `writing/visual-report-html` 1.5.4 · `writing/wb-content-origin` 1.1.0 · `writing/wb-doc-writing` 1.64.4 · `writing/wb-outreach` 1.3.0 · `writing/workplace-expression` 1.0.0 |
@@ -95,7 +95,7 @@
 | 2.8.0 | `engineering/multimodal-intelligence/SKILL.md` |
 | 1.28.0 | `engineering/pi-perception/SKILL.md` |
 | 1.3.1 | `engineering/to-tickets/SKILL.md` |
-| 1.90.0 | `engineering/vi-fact-verification/SKILL.md` |
+| 1.91.0 | `engineering/vi-fact-verification/SKILL.md` |
 | 1.287.11 | `engineering/wb-agent-evaluation/SKILL.md` |
 | 1.17.18 | `engineering/wb-agent-native-cli/SKILL.md` |
 | 2.607.4 | `engineering/wb-artifact-verification/SKILL.md` |
@@ -119,7 +119,7 @@
 | 1.19.2 | `engineering/wb-workspace-architecture/SKILL.md` |
 | 1.23.4 | `engineering/wb-xlsx-delivery/SKILL.md` |
 | 2.46.0 | `meta/agent-evolution/SKILL.md` |
-| 1.59.0 | `meta/di-decision-tradeoff/SKILL.md` |
+| 1.60.0 | `meta/di-decision-tradeoff/SKILL.md` |
 | 1.0.9 | `meta/doc-for-agents/SKILL.md` |
 | 1.22.13 | `meta/knowledge-governance/SKILL.md` |
 | 1.20.0 | `meta/mi-memory/SKILL.md` |
@@ -130,7 +130,7 @@
 | 1.0.0 | `meta/shendeng-psychology/SKILL.md` |
 | 1.15.18 | `meta/skill-hardline-and-curator/SKILL.md` |
 | 1.0.0 | `meta/thinking-model-router/SKILL.md` |
-| 2.28.0 | `meta/ti-critical-reasoning/SKILL.md` |
+| 2.29.0 | `meta/ti-critical-reasoning/SKILL.md` |
 | 1.1.0 | `media/image-processor/SKILL.md` |
 | 1.0.1 | `media/image-to-editable-pptx/SKILL.md` |
 | 1.11.0 | `media/pi-audio/SKILL.md` |
diff --git a/engineering/vi-fact-verification/SKILL.md b/engineering/vi-fact-verification/SKILL.md
index da751e6..2070d69 100644
--- a/engineering/vi-fact-verification/SKILL.md
+++ b/engineering/vi-fact-verification/SKILL.md
@@ -3,7 +3,7 @@ name: vi-fact-verification
 description: 核验事实、来源、数据与验收结论：按来源独立性分级并给出真/误导/夸大/缺证据/假判定。适用：核实论断是否成立、数据是否支撑结论或验收结果是否过关。不适用：代码/脚本生成物跑通测试（转 wb-artifact-verification）或学术参考文献 DOI 核查（转 citation-fabrication-guard）。
 module: VI
 modules: VI,EI
-version: 1.90.0
+version: 1.91.0
 ---
 
 # VI · 事实与结果验证（Verification Intelligence）
@@ -299,14 +299,10 @@ version: 1.90.0
 ## r842A · FDR / BH 校正（全文下沉 `references/r842A_FDR_BH多重检验.md` 留路由行，零丢失）
 
 ## r855B · Cohen κ / Krippendorff α（全文下沉 `references/r855B_标注一致性Kappa与Alpha.md` 留路由行，零丢失）
-
 ## r868C · 辛普森悖论（全文下沉 `references/down_VI_r868C_辛普森悖论.md`：每个子组都占优、合并后可能反过来——先问分层变量；内容零丢失）
-
 ## r879A · PR 曲线与 Average Precision · 全文下沉 `references/down_VI_r879A_PR曲线与平均精度.md`（摘要：precision 与流行度 π 由贝叶斯式绑定、π=0.001 时 precision≈0.087，"AUPRC 普遍优越"是误引（424/167/135 + ρ=0.905），报 AP 须写明 π 与基线）
-
 ## r881A · NRI/IDI 净重分类改善（全文见 `references/r881A_NRI与IDI净重分类改善.md`，摘要：AUC 不动也可能预测改善、continuous/categorical NRI 定义、NRI 非 proper 须配校准与 DCA；内容零丢失）
 ## r884A · 嵌套交叉验证：同一份数据既选超参又报性能，分数必然乐观（VI · 2026-12-02 实拉，Cawley & Talbot JMLR 2010 原论文 + scikit-learn 官方 + EMDGroup 官方，≥2 独立域一手，3 独点；全文见 `references/r884A_嵌套交叉验证与选择偏差.md`）（全文下沉 `references/r895A_Bootstrap乐观偏差校正.md` 留路由行，零丢失）
-
 ## r888A · （全文已下沉至 references/knowledge-base.md 同名小节，r1473 预算下沉）
 ## r891A · 贝叶斯因子 BF：假设检验要给「支持 H0」的证据，不是只能拒绝（VI · 2026-12-04 实拉，≥3 独立域一手，3 独点；全文见 `references/r891A_贝叶斯因子.md`）（全文见 references/knowledge-base.md）
 ## r893A · GRADE 证据确定性分级：按设计定起点、按 5 降级/3 升级域逐项判，不是给个分数（VI · 2026-12-05 实拉，≥2 独立域一手，3 独点）（全文见 references/knowledge-base.md）
@@ -316,7 +312,6 @@ version: 1.90.0
 ## r948A · 事实核验五条：证据是原件的不可变描述符 · 引用回原文而非复制 · 上传与引用分两步 · 证据迁移先预览 · 读取预算下身份不裁（来源：OpenClaw 官方《Knowledge evidence files》`docs.openclaw.ai/plugins/knowledge/evidence.md` 5,956 B / `fea409f27429` +《Knowledge tools》`docs.openclaw.ai/plugins/knowledge/tools.md` 25,115 B / `51fc15eb0035`，2026-11-18 实拉）（全文见 references/knowledge-base.md）
 ## r954A · 审查证据五条：审查器必须在同一沙箱且自身只读 · 审查者不拿宿主上下文 · findings 即完成且不许换引擎 · 补丁要写成可判定前置条件 · 本地检查≠线上健康（来源：OpenClaw 官方《Auto Review》`docs.openclaw.ai/tools/autoreview.md` 5,954 B / `65b745f8159f`、《apply_patch tool》4,785 B / `d57de7c8f067`、《Inspect and diagnose plugins》11,107 B / `3fb180e7262b`，2026-11-19 实拉）（全文见 references/knowledge-base.md）
 ## r1051B · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
-
 ## r1081A · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
 
 ## r1101C · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
@@ -497,3 +492,9 @@ version: 1.90.0
 - 来源标注（2026-12-27）：https://pmc.ncbi.nlm.nih.gov/articles/PMC4015721/；https://arxiv.org/pdf/1508.01227；https://eprints.whiterose.ac.uk/134365/1/Langan_et_al_2018_Research_Synthesis_Methods.pdf；https://pmc.ncbi.nlm.nih.gov/articles/PMC5628734/；https://pmc.ncbi.nlm.nih.gov/articles/PMC5516158/；https://wviechtb.github.io/metafor/reference/misc-recs.html；https://www.jstatsoft.org/article/view/v036i03/v36i03.pdf；https://github.com/wviechtb/metafor ｜ 判重双键全库 `HKSJ`/`Hartung-Knapp` 0 命中；GitHub `Hartung Knapp` 6 仓/`metafor` 890 仓（wviechtb 327★）、`guido-s/meta` 107★；豆包自留地 0 落地
 
 ## r1645C · 横向阅读 Lateral Reading 与 SIFT：先离开原站查来源、click restraint 克制点击（VI · 2026-12-27 实拉，10 站实拉含 GitHub 检索；全文 `references/r1645C_横向阅读LateralReading与SIFT.md`）
+
+## r1647C · GRIM 检验：用样本量×整数粒度反推报告均值是否可能，先筛不可能均值（VI · 2026-12-27 实拉；全文 `references/r1647C_GRIM检验均值不可能性.md`）
+- 独点1：整数数据均值必为 m/(n·k)；若报告 x 有 d 位小数，没有任何 m 使 round(m/(n·k),d)=x，则 GRIM-inconsistent（需 n、digits_x、items_averaged；百分比转 3 位比例更敏感）。
+- 独点2：Brown & Heathers 2017：260 篇中 71 篇可测，36 篇至少 1 个不一致均值、16 篇多个；索取 21 篇数据得 9 篇，9 篇都确认至少 1 处报告错误、3 篇大改；5.27（n=43,k=1,d=2）不可能。
+- 独点3：判据＝先确认整数量表/百分比并抄全 n、k、小数位→用 scrutiny::grim 或候选 m±1 复算→不一致只报“需核实报告错误”不指控造假；一致不代表真实；连续数据无效；GRIMMER/SPRITE/DEBIT 分担 SD/重建；触发词=GRIM test、granularity-related inconsistency、不可能均值。
+- 来源标注（2026-12-27）：https://lhdjung.github.io/scrutiny/articles/grim.html；https://cran.r-project.org/web/packages/scrutiny/scrutiny.pdf；https://api.openalex.org/works/https://doi.org/10.1177/1948550616673876
diff --git a/engineering/vi-fact-verification/references/knowledge-base.md b/engineering/vi-fact-verification/references/knowledge-base.md
index 7c1f450..04f4b13 100644
--- a/engineering/vi-fact-verification/references/knowledge-base.md
+++ b/engineering/vi-fact-verification/references/knowledge-base.md
@@ -27,3 +27,5 @@
 ## r1643C · HKSJ（Hartung–Knapp–Sidik–Jonkman）随机效应元分析：少研究改用 t_{k−1} 与异质性残差方差校正（正文见 `references/r1643C_HKSJ随机效应元分析.md`；零丢失，保留路由不掉链）
 
 ## r1645C · 横向阅读 Lateral Reading 与 SIFT：先离开原站查来源、click restraint 克制点击（正文见 `references/r1645C_横向阅读LateralReading与SIFT.md`；零丢失，保留路由不掉链）
+
+## r1647C · GRIM 检验：用样本量×整数粒度反推均值是否可能，先筛不可能均值（正文见 `references/r1647C_GRIM检验均值不可能性.md`；零丢失，保留路由不掉链）
diff --git "a/engineering/vi-fact-verification/references/r1647C_GRIM\346\243\200\351\252\214\345\235\207\345\200\274\344\270\215\345\217\257\350\203\275\346\200\247.md" "b/engineering/vi-fact-verification/references/r1647C_GRIM\346\243\200\351\252\214\345\235\207\345\200\274\344\270\215\345\217\257\350\203\275\346\200\247.md"
new file mode 100644
index 0000000..b1a14b4
--- /dev/null
+++ "b/engineering/vi-fact-verification/references/r1647C_GRIM\346\243\200\351\252\214\345\235\207\345\200\274\344\270\215\345\217\257\350\203\275\346\200\247.md"
@@ -0,0 +1,55 @@
+# r1647C · GRIM 检验：用样本量×整数粒度反推均值是否可能，先筛“不可能均值”（VI · 2026-12-27 实拉）
+
+> 定位：GRIM（Granularity-Related Inconsistency of Means，粒度相关均值不一致；Brown & Heathers 2017）检验**整数数据**（Likert 量表、人数/次数、百分比）报告的均值/百分比，在给定样本量、题目数和报告小数位下是否数学上可能出现（G2；G7；G19）。
+> 相邻分工：§r1633B statcheck 复算“统计量—自由度—p 值”；§r1624A Benford 查首位分布；§r1639B tortured phrases 查语言指纹；§r1635B 脆性指数查 RCT 显著稳健性。本条管**均值本身的整数粒度可约性**，不检验 p 值也不判造假。
+
+## 一、定义与公式
+
+- **核心约束**：n 名被试、每人得分是 k 个整数项之和/均值时，均值必为 `(n·k)` 分之一个整数。若报告 x 有 d 位小数，则存在整数 m 使 `round(m/(n·k), d) = x`；不存在则该均值与 n、k、d **GRIM-inconsistent**（G2；G7；G16）。
+- **必须显式给的四个参数（G16；G7）**：`x`（报告值）、`n`、`digits_x`（报告小数位，包括尾随 0）、`items_averaged`（k，几道题取均值）；工具无默认值，因为结果依赖全部参数。百分比设 `x_meaning="percentage"`：先除 100 并加 2 位小数作为比例检验（例如 32.5% 的 438 人被当作 0.325/438 的可约性）。
+- **舍入规则（G16）**：报告通常不说明舍入方式；默认 `rounding="up_or_down"` 同时接受 tie 向上/向下。SPSS/Excel 与 R/Python 只在 .5 tie 上有差异；**默认设置下失败 → 所有常见舍入方式下都不一致**。
+- **经典算例**：`grim(x=5.27, n=43, digits_x=2, items_averaged=1, data_type="integer") → FALSE`（G2/G16）；`n=43` 时 226/43=5.2558→5.26、227/43=5.279→5.28，5.27 不在可报告值中。另 `n=16`、2 题均值 `x=2.84` 可用 `items_averaged=2` 检查（G7）。`flying_pigs1` 的 `n=28` 例中 8.97、7.26、9.26 被判 FALSE，2.61、3.64、10.46、7.39 为 TRUE（G16）。
+- **百分比更敏感（G16）**：百分比转化为 3 位小数的比例，如 32.5% / 438 人 → 32.5% 的 438 不能由整数人数凑出（工具输出 FALSE），35.6% / 455 → TRUE；比同位数均值更容易暴露不一致。
+
+## 二、一手证据与规模
+
+- **Brown & Heathers 2017（G19/G21 摘要逐字）**：取 260 篇近期实证心理学期刊文章；能做 GRIM 的 **71 篇**中，**36 篇**至少含 1 个不一致均值，**16 篇**（>20%）含多个不一致；向 21 篇索取数据集，**9 篇**回应；这 9 篇**全部确认至少一处报告错误**，其中 **3 篇需要大范围更正**（作者结论是报告错误而非直接认定造假）。
+- **Wansink Food and Brand Lab 案例（G12 引述）**：GRIM 检查自助披萨文章发现多个不可能均值；原始数据进一步显示样本人数写错和数值算错，说明 GRIM 可作为“回去查原始数据/作者”的触发器。
+- **R/Python 工具生态**：`scrutiny` R 包把 `grim()`/`grim_map()` 与 GRIMMER、DEBIT 等统一；`autoGrim` 用 LLM 抽取论文中的均值并调用 GRIM/其他统计一致性检查（G14；G15；G17；G25）；`pysprite` 是 Heathers 等 SPRITE 的 Python 3 重实现（★7，MIT，GH4），用于从均值和 SD 重建可能样本，不是独立疗效证据。
+- **适用领域（G12；G17）**：最适合小样本、整数计分的心理/教育/调查数据；连续数据（反应时、BMI 等）任意均值都可能，工具直接 `TRUE`（G16），GRIM 无力筛查。
+
+## 三、边界、反模式与误用
+
+- **不一致 ≠ 造假**：可能是报告错、样本量错、漏掉反向计分题、题目数 k 错、四舍五入口径错、剔除被试/加权、把不同子样本当全样本；正确结论只写“按所报 n/k/小数位与默认舍入，该均值不可能”，不能写“造假”或“结论无效”。
+- **一致 ≠ 正确**：GRIM 只查均值可约性，不查 SD、相关性、p 值、样本代表性；“GRIM-consistent”只是通过第一道算术门（G16）。
+- **前提须核对**：数据是否真实整数/量表整数、是否有平均值来自加权/标准化/插补、`n` 是否有效样本、`items_averaged` 是否真的平均了 k 题；这些前提错一个就会把正常值判错。
+- **扩展工具**：均值的 SD 一致性用 GRIMMER（Anaya 2016；`scrutiny::grimmer()` 基于 Allard 解析算法）；二元 SD 用 DEBIT；只有均值/ SD 想重建数据用 SPRITE（G17；GH4）。不要把 GRIM 当完整数据审核。
+- **反模式**：看到 TRUE 就宣称“数据真实”；看到 FALSE 就公开指控作者；忽略舍入与尾随零；把连续数据硬塞 GRIM；只挑单篇/单个均值报告不报未校正的搜索次数与样本。
+
+## 四、可用判据（论文/报告核查）
+
+1. **准入**：确认是“整数计分的均值或百分比”；若非整数/加权/标准化，停止并转 GRIMMER/DEBIT 或人工核查。
+2. **抄全参数**：保留报告原样的小数位（如 5.30 不能写成 5.3）；记 n、k、量表上下界、是否为百分比、是否可能多子组/多题；查表/正文/摘要三处数值是否一致。
+3. **复算**：`grim(x, n, digits_x, items_averaged, data_type="integer", rounding="up_or_down", x_meaning=...)`；或手算候选 `m=round(n*k*x)` 与 `m±1` 的 `m/(n*k)` 是否在报告舍入区间内。任何疑似先复核 n/k 与舍入，再下结论。
+4. **输出三态**：`consistent / inconsistent / undetermined`；附上完全参数（x,n,k,d,rounding）与原文位置；inconsistent 只写“需向作者/原始数据核实报告错误”，并列出可能原因。
+5. **多工具交叉**：statcheck 查 p/df；GRIMMER 查 SD；SPRITE 重建可能数据；Benford/tortured phrases 只做弱线索；把 GRIM 命中作为**线索**不是认定造假证据。
+6. **Agent 自动化**：抽取论文数字时须保留原文片段与页面/表格位置；先人工抽检 20 条参数再扩大；不要把 LLM 抽出的 n/k 当精确值；结果字段含 `x/n/k/d/items_averaged/consistent/reason/source_quote`，缺 n 或 k 标 undetermined。
+
+## 五、来源（2026-12-27 实拉；本组选中 G2/G7/G12/G14/G15/G16/G17/G19/G20/G21/G23/G24/G25/GH4）
+
+- G2 *GRIM basics* · scrutiny vignette（44,486B，`5327fc24def5`）：https://lhdjung.github.io/scrutiny/articles/grim.html
+- G7 *grim: The GRIM test* · rdrr 文档（42,480B，`b9333e1bcc73`）：https://rdrr.io/cran/scrutiny/man/grim.html
+- G16 *GRIM basics* · CRAN vignette 镜像（62,550B，`3ff73bae513c`）：https://cran.r-project.org/web/packages/scrutiny/vignettes/grim.html
+- G17 *scrutiny: Error Detection in Science* CRAN 手册 PDF（380,634B，`130236c52532`）：https://cran.r-project.org/web/packages/scrutiny/scrutiny.pdf
+- G19 OpenAlex 记录（16,416B，`a7bc60ca932f`）：https://api.openalex.org/works/https://doi.org/10.1177/1948550616673876；G21 Semantic Scholar 摘要（1,787B，`1c87ab238805`）；G20 Crossref（4,681B，`6f9e613fd9c9`）同 DOI `10.1177/1948550616673876`：Brown & Heathers (2017) *The GRIM Test*（SPPS 8(4):363–369）
+- G12 *GRIM test* · HandWiki（44,908B，`8832e475a429`）：https://handwiki.org/wiki/GRIM%20test
+- G14 `lhdjung/scrutiny` README（8,005B，`8f0dc4b08378`）：https://raw.githubusercontent.com/lhdjung/scrutiny/main/README.md；G15 仓库页（330,231B，`0ec6d759a261`）：https://github.com/lhdjung/scrutiny（★11，MIT）
+- G23 OpenAlex 记录（16,614B，`6908fe4962df`）：https://api.openalex.org/works/https://doi.org/10.1177/09593543241311861；G24 Crossref（21,091B，`c80567c0ede4`）同 DOI：*Tools of the data detective: A review of statistical methods to detect data and result anomalies in psychology*（Theory & Psychology 2025;35:359–380）
+- G25 `LiefEsbenshade/autoGrim` README（2,571B，`713745eabd32`）：https://raw.githubusercontent.com/LiefEsbenshade/autoGrim/main/README.md；GH4 `QuentinAndre/pysprite` README（9,652B，`233d3710e592`）：https://raw.githubusercontent.com/QuentinAndre/pysprite/master/README.md
+- 失败/弃用：SAGE 原文页/PDF 503，部分 CRAN/GitHub 镜像 403/000，HandWiki 作二手指引；未把摘要转述冒充原文全文。
+
+## 六、判重与落地
+
+- 写前全库（8,036 个文本文件；另扫近 3 日豆包 118 份 / WB 10 份留痕）双键 `GRIM test`=0、`granularity-related inconsistency`=0；旁查 `GRIM` 11 处均为 grimoire/string 偶合，`sprite` 3 处与统计检验无关；不把 GRIMMER/SPRITE/DEBIT 混算为 GRIM 旧条目。
+- **提升层**：工具（`scrutiny::grim` / 自算脚本）／工作流（论文与报告数字质检）／可复用 Skill（GRIM 核查单）。
+- **触发词**：GRIM test、GRIM、granularity-related inconsistency of means、均值粒度不一致、不可能均值、Likert mean check、paper error detection、GRIMMER、SPRITE、DEBIT、均值复算、论文数字体检。
\ No newline at end of file
diff --git "a/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1647_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_VI_WillRogers\347\216\260\350\261\241\344\270\216Weitzman\346\275\230\345\244\232\346\213\211\350\247\204\345\210\231\344\270\216GRIM\346\243\200\351\252\214.md" "b/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1647_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_VI_WillRogers\347\216\260\350\261\241\344\270\216Weitzman\346\275\230\345\244\232\346\213\211\350\247\204\345\210\231\344\270\216GRIM\346\243\200\351\252\214.md"
new file mode 100644
index 0000000..c002081
--- /dev/null
+++ "b/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1647_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_VI_WillRogers\347\216\260\350\261\241\344\270\216Weitzman\346\275\230\345\244\232\346\213\211\350\247\204\345\210\231\344\270\216GRIM\346\243\200\351\252\214.md"
@@ -0,0 +1,174 @@
+# 2026-12-27 学习轮 r1647：三轮实拉 TI / DI / VI — Will Rogers 现象、Weitzman 潘多拉规则、GRIM 检验
+
+- **轮号**：r1647（TaskID 19235033904642；上一轮最新留痕 r1646，`aa97dbb`→`eb2f8c7` 均同仓；本轮接续 +1）
+- **日期**：2026-12-27（UTC+8）
+- **模块轮转**：r1645 TI/DI/VI → r1646 EI/RI/MI → 本轮 r1647 **TI / DI / VI**（KI 论文域排除；同日最近一轮未用到该组）
+- **仓库**：`luotiandong799-coder/AI-Skills`（本地 `/home/user/Doubao/chats/auto-learn/AI-Skills`）
+- **写前 HEAD**：`eb2f8c7`（r1646）；`git pull --ff-only origin main` 已检查，本地领先 16 个提交（待本机/WB 并入 r1642–r1646）
+- **写前判重基线**：`r1647_sources/dedup_before.txt`（扫描时点 2026-12-27T15:34:53+08:00）
+
+## 一、判重基线（写前）
+
+- 全库文本文件 **8,036** 个（`git ls-files` 非二进制计数，HEAD `eb2f8c7`）；近 3 日豆包留痕 **73 / 29 / 16 = 118 份**，WB 留痕 **0 / 10 / 0 = 10 份**。
+- 双键全库 grep（`git grep -I -i -l -F`，大小写不敏感）：
+  - TI：`Will Rogers phenomenon` = **0**；`stage migration` = **0**
+  - DI：`Weitzman` = **0**；`Pandora's rule` = **0**
+  - VI：`GRIM test` = **0**；`granularity-related inconsistency` = **0**
+- 旁查/近似：`Will Rogers` 0；`stage migration survival` 0；`reservation value` 0；`Pandora` 1（旧 r1632 留痕修辞提及，不构成条目）；`GRIM` 11（全为 grimoire/字符串偶合）；`sprite` 3（与统计 SPRITE 无关）；`granularity` 18（通用词）；`38`/`37%` 等最优停止旧条见 §r1537A，不混算。
+- 已落地/判非：辛普森悖论（VI r868C）、非折叠性（TI r1645A）、最优停止/秘书问题（DI r1537A）、statcheck（VI r1633B）、Benford（VI r1624A）等均已存在；本轮选与其不同对象的新条目，不重写旧点。
+
+## 二、信源实拉表（逐站 URL / HTTP / 字节 / SHA1 前 12）
+
+### 2.1 网页 / PDF / API（59 次尝试：HTTP 200×34、202×2、203×1、403×9、405×2、000×3、503×8；可用 31 条）
+
+| ID | URL | HTTP | 字节 | SHA1(12) | 判定 |
+|---|---|---:|---:|---|---|
+| T1 | https://www.nejm.org/doi/full/10.1056/nejm198506203122504 | 403 | 5342 | `9858433126d2` | 失败，弃用 |
+| T2 | https://pubmed.ncbi.nlm.nih.gov/4000199/ | 203 | 5590 | `46fda695a280` | 203 验证页，弃用 |
+| T3 | https://jamanetwork.com/journals/jamainternalmedicine/article-abstract/414411 | 403 | 5385 | `ee06cbe3e073` | 失败，弃用 |
+| T4 | https://jamanetwork.com/journals/jamainternalmedicine/fullarticle/414411 | 403 | 5362 | `b7f9c2c2aba2` | 失败，弃用 |
+| T5 | https://pmc.ncbi.nlm.nih.gov/articles/PMC4841163/ | 200 | 167552 | `9e7d868ee4b8` | 可用，已采用 |
+| T6 | https://www.ncbi.nlm.nih.gov/books/NBK230937/ | 200 | 20541 | `93e724baeee3` | 200 但 reCAPTCHA 挑战页，弃用 |
+| T7 | https://academic.oup.com/jrssig/article/17/1/26/7029515 | 403 | 5288 | `945deea46d0c` | 失败，弃用 |
+| T8 | https://academic.oup.com/jnci/article-pdf/97/17/1248/7686510/dji248.pdf | 403 | 5352 | `d83059fcc19e` | 失败，弃用 |
+| T9 | https://pmc.ncbi.nlm.nih.gov/articles/PMC2376108/ | 200 | 135516 | `4e720d0123d7` | 可用，已采用 |
+| T10 | https://pmc.ncbi.nlm.nih.gov/articles/PMC9789385/ | 200 | 115432 | `272784d6ffa4` | 可用，已采用 |
+| T11 | http://pauldickman.com/survival/handouts/33%20-%20The%20Will%20Rogers%20phenomenon.pdf | 200 | 148972 | `b4e6aaa9d4e3` | 200 但扫描 PDF 仅 4 chars，弃用 |
+| D1 | https://scholar.harvard.edu/files/weitzman/files/optimalsearchbestalternative.pdf | 403 | 442 | `d4268097fd3d` | 失败，弃用 |
+| D2 | http://dspace.mit.edu/bitstream/handle/1721.1/31303/MIT-EL-78-008-05532979.pdf?sequence=1 | 405 | 2117 | `a216e17af386` | 失败，弃用 |
+| D3 | https://people.ischool.berkeley.edu/~hal/Papers/sigir/sigir.pdf | 200 | 56285 | `47ee5488bf4e` | 可用，已采用 |
+| D4 | https://faculty.wcas.northwestern.edu/wol737/Stat.pdf | 200 | 251228 | `688b5dba5938` | 可用，已采用 |
+| D5 | https://www.dpmms.cam.ac.uk/~rrw1/talks/LSEseminar13113.pdf | 200 | 911856 | `2d428855ea9f` | 可用，已采用 |
+| D6 | https://hirotosato0127.github.io/Pandora_Slide.pdf | 000 | 0 | `-` | 失败，弃用 |
+| D7 | https://arxiv.org/pdf/2612.02097v1 | 200 | 587422 | `e9133314f990` | 可用，已采用 |
+| D8 | https://arxiv.org/abs/2612.02097 | 200 | 40052 | `ff57c9ad8bbe` | 可用，已采用 |
+| D9 | https://economics.princeton.edu/wp-content/uploads/2021/01/SFA-Fershtman.pdf | 503 | 98 | `9d435e55b549` | 失败，弃用 |
+| G1 | https://cran.r-universe.dev/scrutiny/doc/grim.html | 403 | 5296 | `e96c421ab74b` | 失败，弃用 |
+| G2 | https://lhdjung.github.io/scrutiny/articles/grim.html | 200 | 44486 | `5327fc24def5` | 可用，已采用 |
+| G3 | https://lhdjung.github.io/scrutiny/articles/grimmer.html | 000 | 0 | `-` | 失败，弃用 |
+| G4 | https://journals.sagepub.com/doi/abs/10.1177/09593543241311861 | 503 | 91 | `24b9a495b95c` | 失败，弃用 |
+| G5 | https://journals.sagepub.com/doi/pdf/10.1177/09593543241311861 | 503 | 91 | `24b9a495b95c` | 失败，弃用 |
+| G6 | https://www.science.org/content/article/meet-data-thugs-out-expose-shoddy-and-questionable-research | 403 | 5533 | `48bef4c78740` | 失败，弃用 |
+| G7 | https://rdrr.io/cran/scrutiny/man/grim.html | 200 | 42480 | `b9333e1bcc73` | 可用，已采用 |
+| G8 | https://seandavi.github.io/scriptorium/concepts/knowledge/critique-techniques/statistical-inconsistency/ | 503 | 91 | `24b9a495b95c` | 失败，弃用 |
+| G9 | https://journals.sagepub.com/doi/10.1177/1948550616673876 | 503 | 91 | `24b9a495b95c` | 失败，弃用 |
+| G10 | https://journals.sagepub.com/toc/sppa/8/4 | 503 | 91 | `24b9a495b95c` | 失败，弃用 |
+| G11 | https://web.stanford.edu/class/archive/cs/cs193v/cs193v.1272/lectures/15/Lecture%20Slides.pdf | 503 | 98 | `9d435e55b549` | 失败，弃用 |
+| G12 | https://handwiki.org/wiki/GRIM%20test | 200 | 44908 | `8832e475a429` | 可用，已采用 |
+| G13 | https://www.grimtest.com/ | 000 | 0 | `-` | 失败，弃用 |
+| G14 | https://raw.githubusercontent.com/lhdjung/scrutiny/main/README.md | 200 | 8005 | `8f0dc4b08378` | 可用，已采用 |
+| G15 | https://github.com/lhdjung/scrutiny | 200 | 330231 | `0ec6d759a261` | 可用，已采用 |
+| T12 | https://ora.ox.ac.uk/objects/uuid:2a24e421-1fb7-4776-aa6a-eae418354883/download_file?safe_filename=Cancer_statistics_-_final_submitted.pdf&type_of_work=Journal+article | 200 | 354466 | `916f6f0c7758` | 可用，已采用 |
+| T13 | https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=4000199&retmode=xml | 200 | 4901 | `bfbb6e355b80` | 可用，已采用 |
+| T14 | https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=16145045&retmode=xml | 200 | 8743 | `96fe7df6b111` | 可用，已采用 |
+| T15 | https://api.openalex.org/works/https://doi.org/10.1056/NEJM198506203122504 | 200 | 17563 | `f5223dd6f694` | 可用，已采用 |
+| T16 | https://api.openalex.org/works/https://doi.org/10.1093/jnci/dji248 | 200 | 24923 | `d2ec72634e48` | 可用，已采用 |
+| T17 | https://api.crossref.org/works/10.1056/NEJM198506203122504 | 200 | 4670 | `58a9d6a223f4` | 可用，已采用 |
+| T18 | https://api.crossref.org/works/10.1093/jnci/dji248 | 200 | 9071 | `e572387faa9f` | 可用，已采用 |
+| T19 | https://scispace.com/pdf/stage-migration-and-grade-inflation-in-prostate-cancer-will-2gimu02gi7.pdf | 202 | 0 | `da39a3ee5e6b` | 202 空壳，弃用 |
+| T20 | https://www.auajournals.org/doi/abs/10.1016/j.juro.2007.08.125 | 403 | 5366 | `b29465a9d0dc` | 失败，弃用 |
+| D10 | https://dspace.mit.edu/bitstream/handle/1721.1/63930/optimalsearchfor00weit.pdf?sequence=1 | 405 | 2117 | `1b1461a63b2f` | 失败，弃用 |
+| D11 | https://people.ischool.berkeley.edu/~hal/Talks/sigir.pdf | 200 | 3415808 | `752ed71df673` | 可用，已采用 |
+| D12 | https://mark.hkust.edu.hk/files/staff/Jun_Kim/Junkim-MS-Nov-2010.pdf | 200 | 445567 | `4a1051646cbe` | 可用，已采用 |
+| D13 | https://infoshako.sk.tsukuba.ac.jp/~databank/pdf/444.pdf | 200 | 601270 | `e540f1042786` | 200 但扫描 PDF 仅 21 chars，弃用 |
+| D14 | https://www.mdc.e.u-tokyo.ac.jp/wp/wp-content/uploads/2023/01/special-lecture-1.pdf | 200 | 597720 | `385d3ffb970f` | 可用，已采用 |
+| G16 | https://cran.r-project.org/web/packages/scrutiny/vignettes/grim.html | 200 | 62550 | `3ff73bae513c` | 可用，已采用 |
+| G17 | https://cran.r-project.org/web/packages/scrutiny/scrutiny.pdf | 200 | 380634 | `130236c52532` | 可用，已采用 |
+| G18 | https://lhdjung.github.io/scrutiny/articles/grimmer.html | 503 | 91 | `24b9a495b95c` | 失败，弃用 |
+| G19 | https://api.openalex.org/works/https://doi.org/10.1177/1948550616673876 | 200 | 16416 | `a7bc60ca932f` | 可用，已采用 |
+| G20 | https://api.crossref.org/works/10.1177/1948550616673876 | 200 | 4681 | `6f9e613fd9c9` | 可用，已采用 |
+| G21 | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1177/1948550616673876?fields=title,abstract,year,authors,venue,externalIds | 200 | 1787 | `1c87ab238805` | 可用，已采用 |
+| G22 | https://www.semanticscholar.org/paper/The-GRIM-Test-Brown-Heathers/365ba5c230f412249aad5dadc98375405b846681 | 202 | 0 | `da39a3ee5e6b` | 202 空壳，弃用 |
+| G23 | https://api.openalex.org/works/https://doi.org/10.1177/09593543241311861 | 200 | 16614 | `6908fe4962df` | 可用，已采用 |
+| G24 | https://api.crossref.org/works/10.1177/09593543241311861 | 200 | 21091 | `c80567c0ede4` | 可用，已采用 |
+| G25 | https://raw.githubusercontent.com/LiefEsbenshade/autoGrim/main/README.md | 200 | 2571 | `713745eabd32` | 可用，已采用 |
+
+**判定汇总**：HTTP 200 中 T6（reCAPTCHA）、T11（扫描件 4 chars）、D13（扫描件 21 chars）不可用；其余 31 条 200 正文/PDF/API 均可读并已采用。202×2、203×1、403×9、405×2、000×3、503×8 未硬重试，均弃用（失败清单与原因见上表）。另：D1 Weitzman 1979 原文 Harvard 镜像 403、D2/D10 MIT DSpace 405，规则公式由 D4/D5/D7 交叉核对；T1/T3/T4/T7/T8 为出版商 403，改用 PubMed XML + PMC + ORA PDF。
+
+### 2.2 GitHub Search（17 条查询，HTTP 200×17）
+
+| 模块 | 查询 | 总仓数 | HTTP | 字节 | SHA1(12) | 判读 |
+|---|---|---:|---:|---:|---|---|
+| TI | Will Rogers phenomenon | 0 | 200 | 55 | `119407a3b745` | 0 仓 |
+| TI | stage migration | 306 | 200 | 366050 | `6f05d5972d6d` | 306 仓多为软件发布阶段噪声，不采用 |
+| TI | stage migration cancer | 2 | 200 | 13135 | `c63db72539b4` | 2 仓均 ★0；`dxsbiostatistics-design/Averted-deaths-calculation`、`ayrtonbangolo0-dev/seer-young-breast-equity` |
+| DI | pandora's rule | 2 | 200 | 11637 | `e99d5e91d656` | 2 仓为卡牌/治理，不相关 |
+| DI | weitzman search | 0 | 200 | 55 | `119407a3b745` | 0 仓 |
+| DI | pandora box search | 0 | 200 | 55 | `119407a3b745` | 0 仓 |
+| VI | grim test | 173 | 200 | 54257 | `2cb693f0e4fd` | 173 仓多为 grimoire/game 噪声，不采用 |
+| VI | granularity-related inconsistency of means | 1 | 200 | 5404 | `5ed8c7544052` | 1 仓 `LiefEsbenshade/autoGrim` ★0（LLM 抽取 + GRIM） |
+| VI | sprite grim psychology | 0 | 200 | 55 | `119407a3b745` | 0 仓 |
+| TI | Will Rogers survival | 0 | 200 | 55 | `119407a3b745` | 0 仓 |
+| TI | stage migration oncology | 0 | 200 | 55 | `119407a3b745` | 0 仓 |
+| DI | pandora box problem | 11 | 200 | 62321 | `e88817b55f59` | 11 仓；`n99joon/Pandora_Box_RL` ★1（DQN/SARSA 基准） |
+| DI | reservation price search | 174 | 200 | 90266 | `8699deea83a5` | 174 仓为房价/机票检索噪声，不采用 |
+| DI | pandora box algorithm | 0 | 200 | 55 | `119407a3b745` | 0 仓 |
+| VI | scrutiny grim | 0 | 200 | 55 | `119407a3b745` | 0 仓 |
+| VI | grimmer test | 29 | 200 | 53610 | `0fa5777be61d` | 29 仓多为 Grim Dawn/游戏噪声，不采用 |
+| VI | pysprite | 12 | 200 | 53404 | `340262f55685` | 12 仓；`QuentinAndre/pysprite` ★7 MIT（SPRITE 重实现） |
+
+### 2.3 GitHub 同类仓库 README 补拉（6 次：200×5、404×1；4 个唯一仓）
+
+| 仓库 | README | HTTP | 字节 | SHA1(12) | 说明 |
+|---|---|---:|---:|---|---|
+| `GH1` | https://raw.githubusercontent.com/dxsbiostatistics-design/Averted-deaths-calculation/main/README.md | 200 | 765 | `ddef96f8714f` | # R code for stage-migration meta-analysis and averted-death modelling |
+| `GH1m` | https://raw.githubusercontent.com/dxsbiostatistics-design/Averted-deaths-calculation/master/README.md | 200 | 765 | `ddef96f8714f` | # R code for stage-migration meta-analysis and averted-death modelling |
+| `GH2` | https://raw.githubusercontent.com/ayrtonbangolo0-dev/seer-young-breast-equity/main/README.md | 200 | 4339 | `a7d72d567a67` | # Post-pandemic stage shift and racial/ethnic gaps in treatment respon |
+| `GH3` | https://raw.githubusercontent.com/n99joon/Pandora_Box_RL/main/README.md | 200 | 346 | `37d46de2e172` | # Pandora_Box_RL Solving the Independent and Correlated Pandora's Box  |
+| `GH4` | https://raw.githubusercontent.com/QuentinAndre/pysprite/master/README.md | 200 | 9652 | `233d3710e592` | pysprite: A Python 3 Re-Implementation of Heathers et al. 'Sample Para |
+| `GH4m` | https://raw.githubusercontent.com/QuentinAndre/pysprite/main/README.md | 404 | 14 | `78fb38f212fa` | 404: Not Found |
+
+## 三、深挖来源与证据（本轮采用 31 条网页/PDF/API + 4 个仓库 README）
+
+### TI · Will Rogers 现象 / Stage Migration
+
+- **原始论文 T13（Feinstein, Sosin & Wells 1985, NEJM 312(25):1604–1608；PMID 4000199）**：1977 年治疗肺队列的总 6 个月生存率、以及三个 TNM 主分期各自的 6 个月生存率，均高于 1953–1964 年队列；1977 队列用了更多新影像检查。把 1977 数据按不受影像技术影响的“症状分期”重算，两队列生存相近，说明 TNM 分期内改善可来自 stage migration。
+- **T12（Oxford ORA *Cancer statistics: a survival guide* PDF）**：Feinstein 肺癌小例——原 I–II 期 67 人 76%（42 人未迁移 84%、25 人迁移 56%），原 III 期 64 人 36%；迁移者 25 人进 III 期后，新 I–II 期 42 人 84%、新 III 期 89 人 42%，两组都升而总数/总生存几乎不变。
+- **T14（Albertsen et al. 2005, JNCI 97(17):1248–1253；PMID 16145045）**：1,858 名 ≤75 岁前列腺癌；2002–2004 年病理盲法重读旧片，Gleason 均分 5.95→6.8（差 0.85，95%CI 0.79–0.91，P<.001）；按当代标准标准化死亡率 1.50 vs 2.08/100 人年（表面低 28%），但总体结局未变，各 Gleason 分层均“改善”。
+- **T9（PMC2376108，Br J Cancer 2002;87:171–174）**：Verona 230 例胃癌；忽略第二、三层淋巴结时 22/230（9.6%）降期；按旧 TNM 87 分类 90/230（39.1%）迁移；新 pN 分类缩小迁移。
+- **T10（PMC9789385，NCDB 2004–2016）**：19,939 名 pN0 膀胱尿路癌；最高 vs 最低淋巴结检出分位（≥26 vs ≤5 枚）调整后死亡风险低 34%；作者提醒“治疗性淋巴结产出”混杂 Will Rogers 效应。
+- **T5（PMC4841163）**：更灵敏影像可“spuriously increase stage-specific survival”；应把 stage migration 列为生存率变化的竞争解释。
+
+### DI · Weitzman 潘多拉规则 Pandora's Rule
+
+- **D4（Olszewski & Weber 2015, *A More General Pandora Rule?*）**：给出保留价 `x_i† = inf{ y : y ≥ −c_i + E[max(y, X_i)] }`（等价于 `c_i = E[(X_i−r_i)^+]`）与 Pandora's rule：按 `x_i†` 降序开盒，遇到奖品 `≥` 所有未开盒 `x_i†` 即停；并证明若效用依赖所有已发现奖品，要对所有参数都存在最优一般化规则，问题须能化归 Weitzman 形式。
+- **D5（Weber & Olszewski 2013, LSE slides）**：单一公式 `x*_i = inf{ y : c_i ≥ E[max{x_i−y,0}] }`；清晰讲述 why reserve price is not expected value。
+- **D7（Choi 2026, arXiv:2612.02097v1）**：完整证明 Pandora's rule（独立奖品、成本 `c_i>0`、可召回、无折现、取最佳或 0）；bundle search 中 gross substitutes 是“统一可索引”的**必要但非充分**条件；广义规则将上行（保留价）与机会成本（替换阈值）分离，优先级可在信念不变时反转。D8 为 arXiv 摘要页。
+- **D3（Varian 1999, *Economics and Search*）**：Box S 必得 6、Box R 50/50 得 10/0；S 的期望值（6）高于 R（5），但因 R 有 option value（可先开后决定是否继续），可能先开 R。用 D4 公式在 c=1、可召回时：r_S=5、r_R=8，先 R 净期望 6.5 > 先 S 的 6.0。
+- **D11 / D12 / D14**：Varian 讲义、Kim et al. 2010（消费者最多只搜约 10–15 个选项）、UTokyo 拍卖讲义，说明其在信息检索、消费者搜索与拍卖中的应用；不作为疗效证据。
+
+### VI · GRIM 检验
+
+- **G19 / G21（Brown & Heathers 2017, SPPS 8(4):363–369；DOI 10.1177/1948550616673876）摘要**：260 篇近期实证心理学期刊文章，71 篇可做 GRIM；36 篇至少 1 个不一致均值，16 篇（>20%）多个；向 21 篇索取数据，9 篇回应；9 篇都确认至少 1 处报告错误，3 篇需要大范围更正。
+- **G2 / G7 / G16（scrutiny vignette、rdrr、CRAN vignette）**：GRIM 对整数/百分比均值做可约性复算；`n`、`digits_x`、`items_averaged` 均无默认；默认 `rounding="up_or_down"` 同时接受 tie 上下舍入，故默认失败=所有常见舍入都不一致；百分比转 3 位小数后更敏感；`5.27,n=43,k=1,d=2` 为 FALSE；`flying_pigs1,n=28` 中 8.97/7.26/9.26 为 FALSE，2.61/3.64/10.46/7.39 为 TRUE；连续数据一律 TRUE（无检验力）。
+- **G17（scrutiny CRAN 手册 PDF）**：包内工具含 GRIM、GRIMMER、DEBIT、SPRITE 等；给出 `grim_map()`、`debit_map()` 等接口与参数（`formula`, `threshold`, `sd_meaning`）。
+- **G12（HandWiki 二手条目）**：GRIM 适用小样本整数计分；Wansink 自助披萨文例中 GRIM 命中不可能均值，原始数据进一步显示 n 写错/数值算错（仅作二手指引，未当原文）。
+- **G14 / G15（`lhdjung/scrutiny` ★11 MIT）**、**G25（`LiefEsbenshade/autoGrim`）**、**GH4（`QuentinAndre/pysprite` ★7 MIT）**：有 R/Python 实现与 LLM 抽取自动化，但 GitHub 检索未见“一步到位”的论文造假判定器；GRIM 命中只能作核查线索。
+
+### GitHub 找同类结论（所有学习的根本）
+
+- **TI**：`Will Rogers phenomenon`/`Will Rogers survival`/`stage migration oncology` 均 0 仓；`stage migration cancer` 仅 2 个 ★0 研究代码仓（Averted-deaths、SEER breast equity）；`stage migration` 306 仓为软件发布阶段噪声。无通用教学/核查实现。
+- **DI**：`weitzman search`/`pandora box search`/`pandora box algorithm` 0 仓；`Pandora's rule` 2 仓为卡牌/治理不相关；`pandora box problem` 11 仓，最高 ★1 的 `n99joon/Pandora_Box_RL` 用 DQN/Deep SARSA 做基准；无成熟通用 Pandora rule 库。
+- **VI**：`granularity-related inconsistency of means` 1 仓 `autoGrim`（★0，LLM 抽取实验）；`grim test` 173 仓多为 grimoire/游戏噪声；`pysprite` 12 仓中 `QuentinAndre/pysprite` ★7 MIT；`lhdjung/scrutiny` ★11 MIT（通过网页检索定位并抓 README 与仓库页）；无权威“造假认定”工具，只有统计一致性初筛。
+
+## 四、本轮独点（3 模块 × 各 1 条，双键均 0 命中）
+
+1. **TI · r1647A · Will Rogers 现象 / Stage Migration**：诊断/分级/分类标准改变把预后介于两组间的迁移者从好组划入相邻差组，导致**相邻两组组内率同时改善而总体率可不变**；判据=跨版本比较组内率先查分类定义/迁移矩阵，改用固定标准重分期/总体率/不变终点；与辛普森悖论、lead-time/length-time bias 分开。可用判据：固定标准重分期、迁移矩阵、总体率、症状分期/总体死亡率；提升层=模型（因果推理）+ 工作流（跨版本指标审计）；触发词=Will Rogers phenomenon、stage migration、分期迁移、分级迁移。来源：T12/T13/T14/T5/T9/T10。落地 `meta/ti-critical-reasoning` v2.29.0。
+2. **DI · r1647B · Weitzman 潘多拉规则（Pandora's Rule）**：保留价 `r_i` 解 `c_i=E[(X_i−r_i)^+]`；按 `r_i` 降序开盒，当前最佳 `τ ≥ 剩余最高 r_i` 即停，取已见最佳；不是按期望值排序，风险/分散度（option value）可让低期望高波动者先查；两盒算例 c=1：r_S=5、r_R=8，先 R 净期望 6.5>先 S 6.0。前提=独立奖品、可召回、无折现、单奖品、风险中性；组合/相关/多奖品不硬套（D4/D7）。可用判据=逐步解 r_i、按保留价排序、停时与总成本对比、两盒 sanity check；提升层=模型+工作流+可复用 Skill；触发词=Pandora's rule、Weitzman rule、reservation price、保留价、序贯搜索。来源：D3/D4/D5/D7/D8/D11/D12/D14。落地 `meta/di-decision-tradeoff` v1.60.0。
+3. **VI · r1647C · GRIM 检验**：整数数据均值必为 `m/(n·k)`；若报告 `x` 有 d 位小数而无任何 m 使 `round(m/(n·k),d)=x`，则 GRIM-inconsistent；需显式 n、digits_x、items_averaged，默认接受 tie 上下舍入；百分比更敏感。Brown & Heathers 2017：71 篇可测中 36 篇≥1 个不一致均值、16 篇多个，9 篇回应数据均确认至少一处报告错误（3 篇大改）。判据=先确认整数/百分比→抄全参数→`scrutiny::grim` 或候选 m±1 复算→仅报“需核实报告错误”，不指控造假；一致≠真实、连续数据无效；提升层=工具+工作流+可复用 Skill；触发词=GRIM test、granularity-related inconsistency、不可能均值。来源：G2/G7/G12/G14/G15/G16/G17/G19/G20/G21/G23/G24/G25/GH4。落地 `engineering/vi-fact-verification` v1.91.0。
+
+## 五、收尾机检（commit 前）
+
+| 检查 | 命令 | 退出码 | 结果 |
+|---|---|---:|---|
+| 技能缺口审计 | `python3 _tools/skill_gap_audit.py` | 0 | 126 个 SKILL.md；硬缺口 0 / 软告警 0；frontmatter/name/description/本地引用/重复标题/KB 同步通过 |
+| 十三模块分类 | `python3 _tools/module_classify.py --check` | 0 | 十三模块主标签 126 个 / 全库 126 个 SKILL.md |
+| 技能索引 | `python3 _tools/verify_skill_index.py` | 0 | 三表实时同步、版本准确、8 类归档、description 非空、无旧路径；全部通过 |
+| 两层索引审计（staged） | `python3 _tools/two_layer_audit.py --staged` | 0 | 扫描 7158 个 md · 已拆自洽 2 个 · HARD 0 · WARN 0 |
+| 空白错误检查 | `git diff --cached --check` | 0 | 通过 |
+
+- 新条目版本：`meta/ti-critical-reasoning` 2.28.0 → **2.29.0**；`meta/di-decision-tradeoff` 1.59.0 → **1.60.0**；`engineering/vi-fact-verification` 1.90.0 → **1.91.0**。
+- SKILL.md 行数：TI **500**（加 5 行路由、删 3 空行，无旧正文丢失）；DI **367**；VI **500**（加 5 行路由、删 4 空行，无旧正文丢失）。
+- 写前 6 个双键均 0 命中（见 §一）；写后仅本轮新增文件包含这些键，不构成旧库重复。
+- 精确暂存：仅 `git add` 本轮 16 个改动/新增文件（不 `git add -A`）；commit 使用 `user.name=doubao`、`user.email=doubao@local`，message `learn(r1647): WillRogers与PandoraRule与GRIM 3独点`。
+- 推送：`git push origin main` 按纪律只试 1 次；若失败即停、不重试、不强推，`r1647.patch` 与 `r1647_record.md` 待本机实例/WB 并入（执行结果以最终交付为准）。
diff --git a/meta/di-decision-tradeoff/SKILL.md b/meta/di-decision-tradeoff/SKILL.md
index 3c1971f..2a5e65a 100644
--- a/meta/di-decision-tradeoff/SKILL.md
+++ b/meta/di-decision-tradeoff/SKILL.md
@@ -3,7 +3,7 @@ name: di-decision-tradeoff
 description: 面向 ≥2 个可行方案做结构化权衡：加权矩阵、等值互换（Even Swaps）、Pros&Cons、Pre-Mortem、机会成本、ICE/RICE 与最优停止/37% 法则。适用：帮我选、对比方案、排优先级（不替用户拍需授权的重大决定）。不适用：单论断因果/真伪分析（转 ti-critical-reasoning）或概率预测（转 pdi-forecasting）。
 module: DI
 modules: DI,TI
-version: 1.59.0
+version: 1.60.0
 ---
 
 # DI · 决策权衡分析（Decision Intelligence）
@@ -359,3 +359,9 @@ version: 1.59.0
 - 独点2：样本量经验规则 `nta/c≥500`（a 不含 none；主效应 c＝最大属性水平数；交互 c＝最大两属性水平乘积；D8 例 4/3/3/3 水平、3 选、12 tasks→56 人）；D6 称 500 是最低线、宜 ≥1000 次/水平，常见 150–1,200，分组每组 ≥200、4 组≥800；D8 推荐按最小可检测效用差做 DCE 功效计算。
 - 独点3：判据＝适用组合/配置间取舍且 3–6 可交易属性→定属性/水平（避开 prohibited pairs）→8–20 tasks/3–6 concepts/加 None/1 repeated＋2 holdout→样本按 power 或 `nta/c≥500`→报 part-worth、range/importance、holdout、None share；反模式＝把 importance 当客观真值、把价格系数当 WTP 曲线、把 stated share 当销量预测、把 3–6 属性硬扩到 20、不报 None；触发词：CBC、choice-based conjoint、联合分析、part-worth、attribute importance、discrete choice experiment、DCE、HB、nta/c。
 - 来源标注（2026-12-27）：https://sawtoothsoftware.com/help/lighthouse-studio/manual/what-is-choice-based-conjoint.html；https://sawtoothsoftware.com/conjoint-analysis；https://content.sawtoothsoftware.com/assets/dd3f6a38-285f-441f-a88c-678d7c8aaffb；https://sprig.com/guides/how-to-run-conjoint-analysis；https://github.com/leeper/cregg ｜ 判重双键全库 `choice-based conjoint`/`part-worth` 0 命中；GitHub `choice-based conjoint` 77 仓/`conjoint analysis R` 83 仓；豆包自留地 0 落地
+
+## r1647B · Weitzman 潘多拉规则 Pandora's Rule：按保留价排序搜索，当前最佳≥剩余最高保留价即停（DI · 2026-12-27 实拉；全文 `references/r1647B_Weitzman潘多拉规则PandoraRule.md`）
+- 独点1：保留价 r_i 解 c_i=E[(X_i−r_i)^+]；Pandora's rule：未开盒中先开 r_i 最高者，当前最佳 τ≥全部剩余 r_i 即停，最后取已见最佳（可召回、无折现、独立分布）。
+- 独点2：不是按期望值排序：必得 6 的盒 S 与 50/50 得 10/0 的盒 R 在 c=1 时 r_S=5、r_R=8→先开 R，净期望 6.5>先开 S 的 6.0；span/option value 让高风险高波动先查。
+- 独点3：判据＝先判独立/可召回/单奖品/风险中性→逐项解保留价排序→当前最佳≥剩余最高保留价即停→报总成本与净收益；组合/相关/多奖品收益不硬套（D4/D7 限制）；触发词=Pandora's rule、Weitzman rule、reservation price、保留价、序贯搜索。
+- 来源标注（2026-12-27）：https://faculty.wcas.northwestern.edu/wol737/Stat.pdf；https://www.dpmms.cam.ac.uk/~rrw1/talks/LSEseminar13113.pdf；https://arxiv.org/pdf/2612.02097v1
diff --git a/meta/di-decision-tradeoff/references/knowledge-base.md b/meta/di-decision-tradeoff/references/knowledge-base.md
index a2981cf..f2586fa 100644
--- a/meta/di-decision-tradeoff/references/knowledge-base.md
+++ b/meta/di-decision-tradeoff/references/knowledge-base.md
@@ -31,3 +31,5 @@
 ## r1643B · SMAA 随机多准则可接受性分析：权重/指标不确定下的排名可接受度与置信因子（正文见 `references/r1643B_SMAA随机多准则可接受性分析.md`；零丢失，保留路由不掉链）
 
 ## r1645B · 选择型联合分析 Choice-Based Conjoint：用被迫取舍反推 part-worth 与属性权重（正文见 `references/r1645B_选择型联合分析ChoiceBasedConjoint.md`；零丢失，保留路由不掉链）
+
+## r1647B · Weitzman 潘多拉规则 Pandora's Rule：按保留价排序搜索，当前最佳≥剩余最高保留价即停（正文见 `references/r1647B_Weitzman潘多拉规则PandoraRule.md`；零丢失，保留路由不掉链）
diff --git "a/meta/di-decision-tradeoff/references/r1647B_Weitzman\346\275\230\345\244\232\346\213\211\350\247\204\345\210\231PandoraRule.md" "b/meta/di-decision-tradeoff/references/r1647B_Weitzman\346\275\230\345\244\232\346\213\211\350\247\204\345\210\231PandoraRule.md"
new file mode 100644
index 0000000..87a3d5a
--- /dev/null
+++ "b/meta/di-decision-tradeoff/references/r1647B_Weitzman\346\275\230\345\244\232\346\213\211\350\247\204\345\210\231PandoraRule.md"
@@ -0,0 +1,52 @@
+# r1647B · Weitzman 潘多拉规则 Pandora's Rule：按保留价排序搜索，当前最佳 ≥ 剩余最高保留价即停（DI · 2026-12-27 实拉）
+
+> 定位：Weitzman（1979）最优搜索问题（Pandora's box / Pandora's rule）——有 n 个盒子，盒 i 的奖品 `X_i ~ F_i` 独立，打开成本 `c_i > 0` 已知；可按任意顺序开盒、可召回已见最佳、无折现、最大化的期望是“已见最高奖品 − 已付开盒成本”。最优策略不是按期望值排序，而是按**保留价（reservation price / Weitzman index）**排序（D4；D5；D7）。
+> 相邻分工：§r1537A 最优停止/秘书问题管“不可召回、只看相对排名、最大化选中唯一最佳的概率”；本条管“可召回、奖品分布与成本已知、最大化期望净收益”的连续搜索与停止。§r1615A IGDT 管概率模型不可定时的鲁棒决策；§r768C minimax regret 管对抗遗憾。
+
+## 一、定义与核心定理
+
+- **保留价（D4 式1；D5）**：盒 i 的保留价 `r_i` 是使“立刻拿 y”与“付 c_i 开盒后取 max(y, X_i)”无差异的最小 y，等价于
+  `c_i = E[(X_i − r_i)^+]`，其中 `（·）^+ = max(·, 0)`。
+  D4 写法：`x_i† = inf{ y : y ≥ −c_i + E[max(y, X_i)] }`。`r_i` 只依赖盒 i 自身的奖品分布与开盒成本，与其他盒独立。
+- **Pandora's rule（D7 定理；D4；D5）**：
+  1. **选择规则**：在未开盒中，先开保留价最高者（若其保留价高于当前已见最佳 τ；否则停止）。
+  2. **停止规则**：当当前已见最高奖品 `τ ≥ 所有未开盒的 r_i` 时停止；若 `r_i > τ`，继续开最高 `r_i` 的盒。
+  3. **选择规则**：停止后取已开盒中最高奖品（无召回时修正不同；本规则含 recall）。
+- **直觉**：保留价不是期望值，而是把“再查一次的机会”折算成的确定性等价；分布越分散/右尾越厚，保留价可以越高——即使期望值更低，也可能先查“高风险高波动”的盒（D3；D11）。
+- **两盒算例（用 D4/D5 公式直接算，c=1、可召回）**：盒 S 必得 6，`r_S = 6 − 1 = 5`；盒 R 以 1/2 得 10、1/2 得 0，`0.5(10−r_R)=1 → r_R=8`。`r_R>r_S` 故先开 R：得 10 则停，得 0 再开 S；净期望 `0.5(10−1)+0.5(6−2)=6.5`。若先开 S：得 6 后因 6<8 仍开 R，净期望 `0.5(10−2)+0.5(6−2)=6.0`。所以“期望值更低但更分散”的 R 应先查（与 D3 的 option value 解释一致）。
+
+## 二、一手扩展与边界
+
+- **一般化限制（D4 Olszewski & Weber 2015）**：Weitzman 模型只覆盖“奖品价值只取决于最终拿到的那个最大奖品”。若效用依赖**所有**已发现奖品（如学生选课收益是各课之和），他们证明：若一个一般化 Pandora 规则要对任意参数都最优，则问题必可化归为 Weitzman 形式；故不能理所当然把保留价规则推广到组合/多奖品收益。
+- **组合搜索的新边界（D7 Choi 2026）**：在 bundle search（终局收益为所选价值之和减 bundle 成本）且任意独立报告分布下，**gross substitutes 是统一可索引的必然而非充分条件**；结构化搜索（重叠收益、递增净成本）下广义规则把“上行空间=保留价”与“机会成本=替换阈值”分开，优先级可在信念不变时反转。
+- **模型前提（D4；D7）**：奖品分布相互独立、`E|X_i|<∞`、成本已知且固定、按序开盒、可召回、无折现、风险中性期望值、终止收益为单个最佳奖品（或外部选项 0）；若盒间奖品相关、存在学习/成本随历史变化、需组合、风险厌恶或非线性效用，不能直接套。
+- **应用面（D3；D12；D14）**：Varian 把其用于信息检索/搜索排序；Kim et al. 2010 用于消费者序贯搜索（选前搜索集、停止与选择三规则；典型消费者只搜 10–15 个选项）；拍卖理论把它当“全信息搜索问题”的基准；也可映射房源、工作、研究课题，以及 agent 的工具/候选逐个试用。
+- **反模式**：按期望值/平均分排序而不是按保留价；到截止时间才停或永不停止；忽略开盒成本把搜索预算耗尽；把保留价与“预测均值/胜率”混为一谈；在有相关性/组合收益/预算联动时照搬；只看最终选中质量，不算总搜索成本。
+
+## 三、可用判据（搜索/评审/Agent 选型）
+
+1. **先判适用**：目标是否为“从多个独立选项中找到单个最佳且可回退”，且可召回、评估成本已知、收益可用统一尺度衡量；若选项会组合产生价值，改用组合搜索/规划。
+2. **估分布与成本**：对每个选项写清 `F_i`（或历史得分分布/分位）与单次评估成本 `c_i`；连续数据可用 `E[(X_i−r_i)^+]=c_i` 数值解，二值 prizes 用 `r_i=H−c_i/p`（低于下界则 `r_i≤0`，不搜）。估算不确定时做敏感性，不把点估计当精确值。
+3. **排序与停止**：按 `r_i` 从高到低排；每轮开当前最高 `r_i` 者；已有最佳 `τ ≥ max r_remaining` 即停；若 `max r_remaining ≤ 0`，直接拿外部选项不搜。
+4. **报三件**：`r_i`（或用于排序的分布/成本假设）、实际开盒序列、停止时 `τ` 与剩余最高 `r`；同时报总成本与净收益；与“按均值排序/固定预算”基线对比。
+5. **审计**：先跑一个两盒 sanity check（必得 6 vs 50/50 10/0，c=1 应 6.5 优于 6.0）；检查是否违反独立/可召回/单奖品假设；组合/相关场景改用 D7 的广义阈值或直接动态规划，不硬套。
+6. **Agent 场景**：评估工具/供应商/候选答案时，把 API 调用、人工审阅、延迟折算为 `c_i`，把评分分布估为 `F_i`；先查高保留价（高上行/高波动）候选，当前最佳超过剩余最高保留价即停；与 §r1537A 的 37% 规则不要混用（那块是只看相对排名、不可召回）。
+
+## 四、来源（2026-12-27 实拉；本组选中 D3/D4/D5/D7/D8/D11/D12/D14）
+
+- D4 Olszewski & Weber (2015). *A More General Pandora Rule?*（PDF 251,228B，`688b5dba5938`）：https://faculty.wcas.northwestern.edu/wol737/Stat.pdf
+- D5 Weber & Olszewski (2013). *A More General Pandora's Rule*（LSE seminar slides，911,856B，`2d428855ea9f`）：https://www.dpmms.cam.ac.uk/~rrw1/talks/LSEseminar13113.pdf
+- D7 Choi (2026). *Understanding Pandora's Rule: Why It Works and When It Works.* arXiv:2612.02097v1（PDF 587,422B，`e9133314f990`）：https://arxiv.org/pdf/2612.02097v1
+- D8 arXiv 摘要页（40,052B，`ff57c9ad8bbe`）：https://arxiv.org/abs/2612.02097
+- D3 Varian (1999). *Economics and Search*（PDF 56,285B，`47ee5488bf4e`）：https://people.ischool.berkeley.edu/~hal/Papers/sigir/sigir.pdf
+- D11 Varian *Economics and Search* 讲义版（3,415,808B，`752ed71df673`）：https://people.ischool.berkeley.edu/~hal/Talks/sigir.pdf
+- D12 Kim, Albuquerque & Bronnenberg (2010). *Online Demand Under Limited Consumer Search*（PDF 445,567B，`4a1051646cbe`）：https://mark.hkust.edu.hk/files/staff/Jun_Kim/Junkim-MS-Nov-2010.pdf
+- D14 UTokyo Market Design Center 讲义（PDF 597,720B，`385d3ffb970f`）：https://www.mdc.e.u-tokyo.ac.jp/wp/wp-content/uploads/2023/01/special-lecture-1.pdf
+- 失败/弃用：Weitzman 1979 原文 Harvard 镜像 403、MIT DSpace 405（未取到全文，公式与定理由 D4/D5/D7 逐字交叉）；D6 连接失败；D9 503；D13 为扫描 21 chars；均不采信。
+- GitHub 检索（2026-12-27）：`Weitzman`/`Weitzman search`/`pandora box search`/`pandora box algorithm` 0 仓；`Pandora's rule` 2 仓均为卡牌/治理非学术实现；`pandora box problem` 11 仓（含 `n99joon/Pandora_Box_RL` ★1，README 346B，`37d46de2e172`，用 DQN/SARSA 做基准）；`reservation price search` 174 仓为房价检索噪声。无成熟 Pandora rule 通用库，规则需自实现。
+
+## 五、判重与落地
+
+- 写前全库（8,036 个文本文件；另扫近 3 日豆包 118 份 / WB 10 份留痕）双键 `Weitzman`=0、`Pandora's rule`=0；旁查 `reservation value`=0、`Pandora` 仅 1 处旧留痕的修辞提及，不构成条目。
+- **提升层**：模型（序贯搜索决策）／工作流（评估预算与停止规则）／可复用 Skill（保留价计算与两盒 sanity check）。
+- **触发词**：Pandora's rule、Pandora's box problem、Weitzman rule、reservation price、reservation value、Weitzman index、optimal search、序贯搜索、保留价、保留价值、搜索停止、搜索顺序、option value、召回搜索。
\ No newline at end of file
diff --git a/meta/ti-critical-reasoning/SKILL.md b/meta/ti-critical-reasoning/SKILL.md
index b843a84..f3be016 100644
--- a/meta/ti-critical-reasoning/SKILL.md
+++ b/meta/ti-critical-reasoning/SKILL.md
@@ -1,7 +1,7 @@
 ---
 name: ti-critical-reasoning
 description: 执行因果推理与批判性思考：Pearl 阶梯与 do-calculus、DAG/后门前门、因果发现、DiD/RDD/IV/中介、贝叶斯因子与证伪偏差检查。适用：辨别相关与因果、评估真实贡献、反事实推演或审论证强度。不适用：多方案权衡选型（转 di-decision-tradeoff）。
-version: 2.28.0
+version: 2.29.0
 module: TI
 modules: TI,EI
 ---
@@ -308,7 +308,6 @@ Oxford 肾病综述逐字：三种方法「similar interpretation as clinical tr
 - `https://academic.oup.com/epirev/article/43/1/130/6294770`（Oxford Epidemiologic Reviews 2021 妊娠期用药综述 WebFetch/Scholar 逐字：反馈结构三型图、三法在非参数无交互时近同而参数化下有别、IPTW 假设更少但不稳定权重、g-formula 复杂联合干预更有效但 g-null paradox 与模型误设、TMLE substitution estimator 不预测样本外）——第三独立域·同行评议综述一手。
 - **判重**：全库 SKILL.md 精确扫描 g-formula/g-computation 在 ti-critical-reasoning 本体 0 命中；仅 engineering/wb-execute-discipline 与 agent-evolution/references/r784A 命中且为异命题（前者豆包自留地 WB 0 落地、后者元学习语境）。本轮补 §13–22 全缺的「时变混杂反馈」处理层，不重述 do-calculus/IV/RDD/TTE 的识别结论；clone-censor-weight（§21.3）已借 IPCW 但未展开 G 方法家族，本轮不重复其宽限期策略。与 r789(OI/EI/SI)/r788(AI/VI/DI)/r787(MI/CI/RI) 九模块结论不复用；B/C 两轮不复用。
 - **未采纳**：具体 gfoRmula/stgest/DTRreg 软件包命令细节、结构嵌套模型波动函数的参数化形式、孕期 SSRI 实证案例的具体数值 —— 属特定实现/特定域结果，不迁移为通用验收判据。
-
 ## 二十四、交错处理时点的 TWFE 偏误与稳健 DiD 估计量（TI · r794A 2026-11-22 实拉，≥2 独立域一手交叉）
 > 与 §13–23 分工：那些处理的是单次或固定时点干预（后门/IV/RDD/DiD/TTE/G 方法）。本节处理「处理在不同单位、不同时点陆续铺开，且处理效应随队列或随时间异质」时，标准双向固定效应（TWFE）回归系数不再是可解释的平均处理效应——这是系数本身的算术缺陷，不是数据脏。
 
@@ -326,7 +325,6 @@ Barrios 三条 takeaway 逐字：①「The bias is arithmetic」——TWFE 是
 - `http://johnmbarrios.com/papers_web/paper_staggered_did.html`（Barrios《Staggeringly Problematic: A Primer on Staggered DiD for Accounting Researchers》Conditionally accepted, Accounting Horizons，WebFetch 200 全文逐字：1000 次模拟均值 −0.236 对真 +0.570 且符号翻转、150 小时规则 TWFE −1.08/CS −1.40/SA −1.12/stacked −1.63 含 SE、预期 +0.188≈21%、GB 权重 timing 53%/never 43%/pre-1990 4%、三条 Key Takeaways、D1–P3 的 17 项 checklist、HonestDiD 与 Roth 2022）——第二独立域·同行评议方法 Primer 一手。
 - **判重**：全库 SKILL.md 精确扫描 `Goodman-Bacon` / `Callaway` / `staggered` / `TWFE` / `负权重` 命中仅 meta/agent-evolution §长期实验的「time-staggered treatments start a second copy later」（A/B 实验收敛检验异命题，非交错 DiD）；`交错DID`/`多期DID`/`交叠DID` 全库 0。本轮补的是 §13–23 全缺的「处理时点交错 + 效应异质」这一设计层，不重述后门/IV/RDD/TTE/G 方法的识别结论。豆包自留地 WB 0 落地。与 r793(OI/EI/SI)/r792(VI/AI/DI)/r791(MI/CI/RI) 九模块及 B/C 两轮不复用。
 - **未采纳**：具体 Stata/R `csdid`/`bacondecomp` 命令与安装细节、Triple Differences / 溢出 / 非线性设定的展开、150 小时规则的经济学解释 —— 属特定实现/特定域结果，不迁移为通用验收判据。
-
 ## 三十二、中介分析：拆总效应前先声明 estimand，CDE / NDE / IDE 不能混报（r795A 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点）
 
 §13–23 全在「图上识别总效应」，本章管「总效应已经识别，还要不要拆成直接/间接」——拆之前先定 estimand，换个 estimand 就是另一个问题，不是同一个数的两种算法。
@@ -339,7 +337,6 @@ Barrios 三条 takeaway 逐字：①「The bias is arithmetic」——TWFE 是
 
 - **判重：全库 `mediation` 4 命中均为后门/前门/调整集语境（TI §「条件于中介 M 会改变估计对象」仅一句），中介分析专节 0；与 §20 RDD、§13–23 识别策略分工不复用。豆包自留地 WB 0 落地。**
 - **来源与诚信**：https://europepmc.org/articles/PMC11821701（Schuler 等，Health Serv Outcomes Res Methodol，2024-04-12，WebFetch 200 逐字：NDE+NIE=总效应 / CDE 定义 / interventional 假设更少但不分解）；https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12261401/（Gervais 等，2025，WebFetch 200 逐字：中间混杂下 natural effects 不可识别 / 无中间混杂时 IDE 退化为 NDE / 不满足单调性与严格中介零准则）。imai.princeton.edu/research/mediation.html WebFetch failed；FTP UCLA r379 PDF 非文本；均不冒充一手。 逐字全文与判非见 `references/r795A_中介分析.md`。
-
 ## 三十三、倾向得分：先定 estimand 再选匹配/加权，PS 不是结局模型（r796A 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点）
 §13–32 管「图上识别总效应」，本章管观察数据里另一种降维：把一堆协变量压成一个处理概率，用它做平衡而非预测结局。
 **独点1** estimand 先行：ATE↔IPTW（`w=1/e` 处理组、`1/(1−e)` 对照组）、ATT↔匹配、ATO↔overlap weights（每个单位权重∝被分到对立组的概率，有界且在该类平衡权重中渐近方差最小）。判据：方案只写「用了 PSM/IPW」却没声明目标人群（ATE/ATT/ATO）→ 不合格。Austin 逐字：PS 是「probability of treatment assignment conditional on observed baseline characteristics」且是 balancing score。
@@ -347,7 +344,6 @@ Barrios 三条 takeaway 逐字：①「The bias is arithmetic」——TWFE 是
 **独点3** PS 只由处理前协变量估计「处理概率」，用途是设计与平衡，把研究设计与结局分析分离；禁止把 PS 当结局预测模型、禁止纳入处理后变量。残余系统差异存在时须迭代修改 PS 模型而不是直接接受结果。
 - **判重：全库 `倾向得分`/`propensity score` 命中仅 TI §r778/RDD 判重语句，本体 0 专节；与 §13 后门、§20 RDD、§32 中介分工不复用。豆包自留地 WB 0 落地。**
 - **来源与诚信**：https://europepmc.org/articles/PMC3144483（Austin，Multivariate Behav Res 46(3)，2011，WebFetch 200 逐字：PS 定义/balancing score/SMD<0.1/残余差异需修改模型/ATT 定义）; https://pmc.ncbi.nlm.nih.gov/articles/PMC9980423/（Medaglio 等，J Am Coll Clin Pharm 5(4)，2022，WebFetch 200 逐字：SMD≤0.1/common support/裁尾部/设计与分析分离）; https://arxiv.org/abs/1404.1785（Li/Morgan/Zaslavsky，arXiv:1404.1785，JASA 2018，WebFetch 逐字：overlap weights 权重∝对立组概率/有界/渐近方差最小）。tandfonline PDF 反爬、PMC 部分 URL HHS 拦截、Harvard 教材页 404；均未冒充一手。ATO 命名仅检索级证据已标注。 逐字全文与判非见 `references/r796A_倾向得分.md`。
-
 ## 阴性对照 NCO/NCE：可经验证伪的偏倚探针（TI · r797A 2026-11-23）
 §22 E-value 量化「要多强混杂才能解释掉」，本章管**用一个已知无因果效应的对照变量当探针，经验检验偏倚是否存在**——解析阈值 vs 经验探针，正交不合并。
 **独点1** NCO 不被暴露因果影响但与结局共享病因；NCE 不因果影响结局但与暴露共享病因。前提「控制关联必为虚假」是演绎推出（非经验假设）：控制关联里只剩偏倚，故可当探针。Arnold 2016 把结构从「未测混杂」扩到选择偏倚/测量偏倚。
@@ -496,3 +492,9 @@ Barrios 三条 takeaway 逐字：①「The bias is arithmetic」——TWFE 是
 - 来源标注（2026-12-27）：https://escholarship.org/content/qt0pg6471b/qt0pg6471b_noSplash_0809a8000017215cf16cf67fb4d738e7.pdf?t=rhi25k；https://cran.r-project.org/web/packages/sensemakr/vignettes/sensemakr.html；https://raw.githubusercontent.com/carloscinelli/sensemakr/master/README.md；https://cran.r-project.org/web/packages/sensemakr/sensemakr.pdf；https://github.com/carloscinelli/sensemakr；https://github.com/nlapier2/PySensemakr ｜ 判重双键全库 `sensemakr`/`robustness value` 0 命中；GitHub 同类 `sensemakr` 15 仓/`omitted variable bias sensitivity` 11 仓；豆包自留地 0 落地
 
 ## r1645A · 非折叠性 Noncollapsibility：OR/HR 条件与边际估计不是同一把尺，变化不等于混杂（TI · 2026-12-27 实拉，9 站实拉含 GitHub 检索；全文 `references/r1645A_OR非折叠性Noncollapsibility.md`）
+
+## r1647A · Will Rogers 现象 stage migration：重分类能让相邻两组组内率同时变好、总体不变（TI · 2026-12-27 实拉；全文 `references/r1647A_WillRogers现象StageMigration.md`）
+- 独点1：新影像/病理/分级标准把中间预后者从好组迁入相邻差组时，两组组内率同时上升而总体不变；Feinstein 1985 肺队列总生存与 TNM 三期均升，但不受检测影响的症状分期生存相近。
+- 独点2：证据：肺癌迁移例 42 人中 25 人迁移→I–II 84% vs 原 76%、III 42% vs 原 36%；前列腺癌盲法重读 Gleason 5.95→6.8、标准化死亡率 1.50 vs 2.08/100 人年（表面低 28%）而总体结局未变。
+- 独点3：判据＝跨时间/中心比较组内率先查分类标准与迁移矩阵→用固定标准重分期/总体率/不变终点核对→把 stage migration 与真实疗效、lead-time/length-time 并列竞争解释；触发词=Will Rogers phenomenon、stage migration、分期迁移、分级迁移。
+- 来源标注（2026-12-27）：https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=4000199&retmode=xml；https://pubmed.ncbi.nlm.nih.gov/16145045/；https://pmc.ncbi.nlm.nih.gov/articles/PMC2376108/
diff --git a/meta/ti-critical-reasoning/references/knowledge-base.md b/meta/ti-critical-reasoning/references/knowledge-base.md
index 80c379b..9bcde30 100644
--- a/meta/ti-critical-reasoning/references/knowledge-base.md
+++ b/meta/ti-critical-reasoning/references/knowledge-base.md
@@ -160,3 +160,5 @@
 ## r1643A · sensemakr 稳健性值 RV：未观测混杂需同时解释处理与结局多大残差方差才能推翻结论（正文见 `references/r1643A_sensemakr稳健性值RV.md`；零丢失，保留路由不掉链）
 
 ## r1645A · 非折叠性 Noncollapsibility：OR/HR 条件与边际估计不是同一把尺，变化不等于混杂（正文见 `references/r1645A_OR非折叠性Noncollapsibility.md`；零丢失，保留路由不掉链）
+
+## r1647A · Will Rogers 现象 stage migration：重分类能让相邻两组同时“变好”，整体却不变（正文见 `references/r1647A_WillRogers现象StageMigration.md`；零丢失，保留路由不掉链）
diff --git "a/meta/ti-critical-reasoning/references/r1647A_WillRogers\347\216\260\350\261\241StageMigration.md" "b/meta/ti-critical-reasoning/references/r1647A_WillRogers\347\216\260\350\261\241StageMigration.md"
new file mode 100644
index 0000000..15aa96e
--- /dev/null
+++ "b/meta/ti-critical-reasoning/references/r1647A_WillRogers\347\216\260\350\261\241StageMigration.md"
@@ -0,0 +1,53 @@
+# r1647A · Will Rogers 现象 Stage Migration：重分类能让相邻两组同时“变好”，整体却不变（TI · 2026-12-27 实拉）
+
+> 定位：Will Rogers 现象（Will Rogers phenomenon）指诊断/分级/分类标准改变后，一部分人从“好组”被重划入相邻“差组”；若迁移者的结局介于原组非迁移者与目标组非迁移者之间，则**两个组的组内率同时改善，但个体结局与总体率可以不变**（T12；T13）。
+> 相邻分工：辛普森悖论管合并/分层的权重与构成反转；§r1645A 非折叠性管条件/边际度量；lead-time / length-time bias 管筛查提前诊断与惰性病例；本条专管**分类边界迁移造成的组内率假象**。
+
+## 一、定义与经典机制
+
+- **命名来源（T12）**：源自 Will Rogers 大萧条段子——俄克拉何马人迁到加州后“提高了两个州的平均智力”；Feinstein 1985 用其比喻癌症分期迁移。
+- **算术条件**：设原好组非迁移者结局率 a、迁移者 m、原差组非迁移者 b，且 `a > m > b`。把 m 从好组移到差组后，好组均值升到 (a 组剩余)、差组均值升到（m 与 b 的混合），两边都比原组高；但总体加权均值不变（只是重新分组，未改变任何人结局）。
+- **Feinstein 1985 原始发现（T13）**：1977 年治疗肺队列的总六个月生存率及三个 TNM 主分期分别高于 1953–1964 年同机构队列；但 1977 队列接受了更多新影像检查，旧诊断数据下已知的“零时移”加上新查出沉默转移造成 stage migration。按不受诊断技术影响的**症状分期**重算，两队列生存率相近。
+- **典型方向**：更灵敏影像发现原本沉默的转移→一部分原“局限期”患者改判“区域/远处转移”；局部期平均侵袭性下降，转移期加入预后相对较好的迁移者，于是**两个分期生存率都上升**（T5）。
+
+## 二、一手证据与量级
+
+- **肺癌六个月生存示例（T12，改编自 Feinstein）**：原 I–II 期 67 人 76%（其中 42 人未迁移、25 人迁移）；原 III 期 64 人 36%。迁移者 25 人 56%，未迁移 42 人 84%，留在原 III 期的 64 人 36%。新分期下：I–II 期 42 人 84%（原 76%），III 期 89 人 42%（原 36%）；总人数与总生存几乎未变。
+- **前列腺癌分级迁移（T14，Albertsen et al. 2005 JNCI）**：1,858 名 ≤75 岁前列腺癌队列；2002–2004 年病理盲法重读旧切片，Gleason 均分从 **5.95→6.8**（差 0.85，95%CI 0.79–0.91，P<.001）；按当代评分标准化的死亡率 **1.50 vs 2.08 / 100 人年，表面低 28%**，但总体结局未变，且所有 Gleason 分层都“改善”。
+- **胃癌淋巴结分期（T9）**：Verona 230 例；忽略第二、三层淋巴结时 22/230（**9.6%**）降期；若用 TNM 87 旧分类则 90/230（**39.1%**）迁移；新 pN 分类把迁移压到较小量级。
+- **膀胱癌淋巴结检出数（T10，NCDB 2004–2016）**：19,939 名 pN0 尿路上皮癌根治性膀胱切除患者；调整后最高淋巴结检出分位（≥26 枚）比最低（≤5 枚）死亡风险低 **34%**；作者强调“治疗性淋巴结产出”不能忽略 Will Rogers 效应（检出越多越可能把微转移归入 N+）。
+- **综述定位（T5）**：更灵敏影像使 stage migration 可“spuriously increase stage-specific survival”；局限期与区域期生存率可同时上升，应把分期迁移列为生存率解释的竞争假设。
+
+## 三、边界与反模式
+
+- **不是“没有真进步”**：真实治疗进步与分期迁移可以叠加；必须用不受分类变化影响的终点（如总体死亡率、症状分期、固定分类重算、从头重分期）分离。
+- **不是辛普森悖论本身**：辛普森强调不同层权重/构成导致合并-分层方向反转；本条强调分类边界改变后相邻两组同时抬升、总体率近似不变。
+- **不是 lead-time / length-time bias**：lead-time 是筛查把诊断时点提前使生存时间变长；length-time 是筛查更易捕获惰性病例；二者改变诊断时点和病例谱，本条改变的是**分组归属**。
+- **成立条件**：迁移者结局确在原组非迁移者与目标组非迁移者之间，且分类变动与预后/边界位置相关；若重分类与结局无关或迁移者两端都不相邻，不一定出现。
+- **常见反模式**：跨年代比较 stage-specific 生存率却不检查分期定义/影像/病理流程；把组内生存率提高直接归功于新疗法；把分级重读造成的“低危病例减少”当真实流行病学下降；在绩效/风控/评分体系里改阈值后只看分组均分、不看总体与迁移矩阵。
+
+## 四、可用判据（审计/数据核查）
+
+1. **触发**：比较跨时间/跨中心/跨版本的组内率（生存率、缓解率、准确率、风险等级）时，若诊断标准、影像/病理流程、评分阈值或入组规则变过，先做 Will Rogers 检查。
+2. **查分类不变性**：确认两组是否用同一测量/同一决策规则；找重读切片、双分期、迁移矩阵或新旧分类对照；能重算就用同一固定标准重分期/重打分。
+3. **重算三件**：旧分组 vs 新分组的各组 N 与率、迁移人数/比例、总体率；若“各组都变好但总体不变且组间比例变动”，支持迁移假象。
+4. **找不变终点**：总体死亡率/原始症状分期/客观机械指标；或把历史样本按当代标准盲法重评（T14 的做法）。
+5. **汇报竞争解释**：真实治疗/干预效应、lead-time/length-time、病例谱变化、统计波动与分类迁移并列；不要单因果归功。
+6. **Agent/评测延伸**：改 rubric/阈值/评分分桶会让“各档通过率”同时变好；必须锁定 rubric 版本、记录迁移矩阵与总体通过率，不能只看分档指标宣称模型进步。
+
+## 五、来源（2026-12-27 实拉；本组选中 T5/T9/T10/T12/T13/T14 + 元数据）
+
+- T13 Feinstein, Sosin & Wells (1985). *The Will Rogers phenomenon. Stage migration and new diagnostic techniques as a source of misleading statistics for survival in cancer.* N Engl J Med 312(25):1604–1608（PubMed XML 4,901B，`bfbb6e355b80`）：https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=4000199&retmode=xml（PMID 4000199；DOI 10.1056/NEJM198506203122504）
+- T12 *Cancer statistics: a survival guide*（ORA 提交版 PDF 354,466B，`916f6f0c7758`）：https://ora.ox.ac.uk/objects/uuid:2a24e421-1fb7-4776-aa6a-eae418354883/download_file?safe_filename=Cancer_statistics_-_final_submitted.pdf&type_of_work=Journal+article
+- T14 Albertsen et al. (2005). *Prostate cancer and the Will Rogers phenomenon.* J Natl Cancer Inst 97(17):1248–1253（PubMed XML 8,743B，`96fe7df6b111`）：https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=16145045&retmode=xml（DOI 10.1093/jnci/dji248）
+- T5 *When Do Changes in Cancer Survival Mean Progress?* PMC4841163（167,552B，`9e7d868ee4b8`）：https://pmc.ncbi.nlm.nih.gov/articles/PMC4841163/
+- T9 *The new TNM classification of lymph node metastasis minimises stage migration problems in gastric cancer patients.* Br J Cancer 2002;87:171–174，PMC2376108（135,516B，`4e720d0123d7`）：https://pmc.ncbi.nlm.nih.gov/articles/PMC2376108/
+- T10 *The Phenomenon of “Therapeutic” Nodal Yield at Cystectomy for Bladder Cancer.* PMC9789385（115,432B，`272784d6ffa4`）：https://pmc.ncbi.nlm.nih.gov/articles/PMC9789385/
+- 元数据交叉核验：OpenAlex T15（17,563B，`f5223dd6f694`）https://api.openalex.org/works/https://doi.org/10.1056/NEJM198506203122504；T16（24,923B，`d2ec72634e48`）https://api.openalex.org/works/https://doi.org/10.1093/jnci/dji248；Crossref T17（4,670B，`58a9d6a223f4`）/T18（9,071B，`e572387faa9f`）同 DOI。
+- 失败/弃用：NEJM、JAMA、OUP 页面 403；NCBI Bookshelf 返回 reCAPTCHA 200 页面；Dickman PDF 为扫描件（4 chars）；不使用为证据。GitHub 检索：`Will Rogers phenomenon`/`Will Rogers survival`/`stage migration oncology` 0 仓，`stage migration cancer` 2 仓均 ★0（`dxsbiostatistics-design/Averted-deaths-calculation` README 765B，`ddef96f8714f`；`ayrtonbangolo0-dev/seer-young-breast-equity`），说明有分析代码但无通用教学/评测实现；`stage migration` 306 仓多为软件发布阶段，噪声不采用。
+
+## 六、判重与落地
+
+- 写前全库（8,036 个文本文件；另扫近 3 日豆包 118 份 / WB 10 份留痕）双键 `Will Rogers phenomenon`=0、`stage migration`=0；旁查 `Will Rogers`=0、`stage migration survival`=0。
+- **提升层**：模型（因果/统计推理）／工作流（跨版本指标比较审计）。
+- **触发词**：Will Rogers phenomenon、Will Rogers effect、stage migration、grade migration、stage reclassification、分期迁移、分级迁移、威利·罗杰斯现象、生存率假象、组内生存率同时上升。
\ No newline at end of file
diff --git "a/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md" "b/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
index b12d8c6..118b0de 100644
--- "a/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
+++ "b/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
@@ -15,11 +15,11 @@
 - `engineering/wb-instruction-prior` · 1.15.9 · 标签 TI,EI,SI
 - `meta/shendeng-psychology` · 1.0.0 · 标签 TI,DI,EI
 - `meta/thinking-model-router` · 1.0.0 · 标签 TI,DI,RI,EI
-- `meta/ti-critical-reasoning` · 2.28.0 · 标签 TI,EI
+- `meta/ti-critical-reasoning` · 2.29.0 · 标签 TI,EI
 
 ### DI 决策｜多方案权衡（1 个主模块技能）
 
-- `meta/di-decision-tradeoff` · 1.59.0 · 标签 DI,TI
+- `meta/di-decision-tradeoff` · 1.60.0 · 标签 DI,TI
 
 ### EI 执行｜计划/约束/复用/验收（18 个主模块技能）
 
@@ -44,7 +44,7 @@
 
 ### VI 验证｜事实/正确性/完成度（10 个主模块技能）
 
-- `engineering/vi-fact-verification` · 1.90.0 · 标签 VI,EI
+- `engineering/vi-fact-verification` · 1.91.0 · 标签 VI,EI
 - `engineering/wb-agent-evaluation` · 1.287.11 · 标签 VI
 - `engineering/wb-artifact-verification` · 2.607.4 · 标签 VI
 - `engineering/wb-code-review` · 1.17.8 · 标签 VI,EI
diff --git a/module-memory/DI/MEMORY.md b/module-memory/DI/MEMORY.md
index b338605..43aa24d 100644
--- a/module-memory/DI/MEMORY.md
+++ b/module-memory/DI/MEMORY.md
@@ -214,3 +214,6 @@
 - ｜2026-12-27｜meta/di-decision-tradeoff v1.59.0（r1645B）｜CBC=让受访者在完整属性组合的 choice task 中选优（或 None），用 MNL/HB 分解 part-worth；典型 3–6 属性×3–5 水平、8–20 tasks、3–6 concepts/task、level balance+near orthogonality 的 controlled random design + fixed holdout；utility 仅同属性内可比，importance=各属性 part-worth range 占全部 range 之和×100%，受 level range 左右｜证据：Sawtooth D1/D2/D3/D5/D6 + Sprig D8；落 references/r1645B_选择型联合分析ChoiceBasedConjoint.md §一
 - ｜2026-12-27｜meta/di-decision-tradeoff v1.59.0（r1645B）｜样本量：`nta/c≥500`（a 不含 none；主效应 c=最大属性水平数，交互 c=最大两属性水平乘积）；D8 例 4/3/3/3 水平×3 选×12 tasks→56 人；D6 称 500 是最低线、宜每主效应水平≥1000 次代表，常见 150–1,200，分组每组≥200、4 组≥800；D8 推荐先定最小可检测效用差用 DCE 功效计算｜证据：Orme D6 第 7 章 + D8 样本量节 + de Bekker-Grob 2015（转引）；落 §二
 - ｜2026-12-27｜meta/di-decision-tradeoff v1.59.0（r1645B）｜判据=适用组合/配置间取舍且有 3–6 可交易属性→定属性/水平（避 prohibited pairs）→8–20 tasks/3–6 concepts/None/1 repeated+2 holdout→按 power 或 nta/c≥500 取样本→报 part-worth、range/importance、holdout、None share；反模式=把 importance 当客观真值、把价格系数当 WTP 曲线、把 stated share 当销量预测、无 None、属性硬扩到 20；触发词=CBC、choice-based conjoint、联合分析、part-worth、attribute importance、discrete choice experiment、DCE、HB、nta/c｜证据：D8 边界/误读节 + D2 utilities 节 + D1 任务结构；落 §三/四
+- ｜2026-12-27｜meta/di-decision-tradeoff v1.60.0（r1647B）｜Weitzman Pandora rule：独立盒 i 奖品 X_i~F_i、打开成本 c_i；保留价 r_i 解 c_i=E[(X_i−r_i)^+]；先开 r_i 最高且 r_i>当前最佳 τ 的盒，τ≥全部剩余 r_i 即停，取已见最佳（可召回、无折现）｜证据：Olszewski & Weber 2015（D4）+ Weber & Olszewski 2013（D5）+ Choi 2026 arXiv:2612.02097（D7）；落 references/r1647B_Weitzman潘多拉规则PandoraRule.md §一
+- ｜2026-12-27｜meta/di-decision-tradeoff v1.60.0（r1647B）｜不是按期望值排序：S 必得 6、R 50/50 得 10/0、c=1→r_S=5,r_R=8→先开 R，净期望 6.5>先开 S 的 6.0（option value）；D4 证明一般效用依赖所有奖品时，若统一 Pandora 规则对所有参数最优则必可化归 Weitzman；D7 bundle search 中 gross substitutes 必要非充分｜证据：D3 第3节 + D4 + D7；落 §二
+- ｜2026-12-27｜meta/di-decision-tradeoff v1.60.0（r1647B）｜判据=先判独立/可召回/单奖品/风险中性/成本已知→逐盒解 r_i→按 r_i 降序开盒→τ≥max剩余 r_i 停→报总成本与净收益，与均值排序基线比；组合/相关/多奖品/风险厌恶不硬套；触发词=Pandora's rule、Weitzman rule、reservation price、reservation value、保留价、序贯搜索｜证据：D4 式1 + D7 定理 + D3；落 §三/四
diff --git a/module-memory/TI/MEMORY.md b/module-memory/TI/MEMORY.md
index 4801e5a..bcfca14 100644
--- a/module-memory/TI/MEMORY.md
+++ b/module-memory/TI/MEMORY.md
@@ -174,3 +174,6 @@
 - ｜2026-12-27｜meta/ti-critical-reasoning v2.28.0（r1645A）｜非折叠性=条件效应与跨层边际效应不等，可在无混杂/无效应修饰/随机化平衡时发生；logit OR、Cox HR 非折叠，identity/log link 的 RD/RR 线性可折叠；机制是 logit(E[Y|D])≠E[logit]，边际 OR 向 1 衰减｜证据：Huitfeldt 2019 PMC6322247 + Daniel 2021 PMC7986756 + Whitcomb 2021 PMC8530151；落 references/r1645A_OR非折叠性Noncollapsibility.md §一
 - ｜2026-12-27｜meta/ti-critical-reasoning v2.28.0（r1645A）｜change-in-estimate 10% 判据在 logistic 可误判（仅预测结局的协变量也改 OR）；T17 例两层条件 OR 都 9、合并边际 OR 5.4（A 层扩 3 倍→6）；T8 例各层 OR=3.00 vs 边际 2.33；T12 例条件排序选 B 而边际排序选 C（75% 人群 B 更好）｜证据：Schuster 2021 PMC8259440 + Morris 2022 PMC9014627 + Phillippo 2025 RSM；落 §二
 - ｜2026-12-27｜meta/ti-critical-reasoning v2.28.0（r1645A）｜判据=先写 estimand（个体/同层条件 vs 总体边际）→看度量（OR/HR 非折叠）→遇校正前后 OR 变化先拆混杂/非折叠/抽样→要总体效应用 g-computation/IPW 标准化并报边际 OR/RD/RR→排序冲突时报告方向并按关键效应修饰因子分层；反模式=把 OR 变化当混杂、横比不同协变量集 OR、比条件/边际 SE 功效；触发词=noncollapsibility、non-collapsibility、非折叠性、conditional estimand、marginal estimand、change-in-estimate、边际 OR、条件 OR｜证据：同上 + T19 + Greenland & Pearl R-369；落 §三/四
+- ｜2026-12-27｜meta/ti-critical-reasoning v2.29.0（r1647A）｜Will Rogers 现象/stage migration=分类标准（新影像、病理/分级重读）把预后介于两组之间的中间者从好组迁入差组，使两组组内率同时上升而总体不变；Feinstein 1985 肺队列 TNM 各期 + 总 6 月生存均升，但症状分期生存相近｜证据：Feinstein NEJM 1985（PubMed 4000199）+ ORA Significance PDF + PMC4841163；落 references/r1647A_WillRogers现象StageMigration.md §一
+- ｜2026-12-27｜meta/ti-critical-reasoning v2.29.0（r1647A）｜量级：肺癌迁移例 42 人中 25 人迁至 III 期→I–II 84% vs 76%、III 42% vs 36%；前列腺癌 1,858 人盲法重读 Gleason 5.95→6.8（+0.85），标准化死亡率 1.50 vs 2.08/100 人年（表面低 28%）但总体结局未变；胃癌旧 TNM 迁移 39.1%（90/230），膀胱癌高淋巴结检出 vs 低死亡 HR 低 34%｜证据：JNCI 2005（PMID 16145045）+ PMC2376108 + PMC9789385 + T12；落 §二
+- ｜2026-12-27｜meta/ti-critical-reasoning v2.29.0（r1647A）｜判据=跨时间/中心比较组内率先查诊断/分级/分期标准变没变→看迁移矩阵/固定标准重分期/总体率与不变终点→把 stage migration 与真实疗效、lead-time/length-time 并列→反模式=跨版本比 stage-specific 生存率不查分期；触发词=Will Rogers phenomenon、stage migration、分期迁移、分级迁移｜证据：同上 + T5；落 §三/四
diff --git a/module-memory/VI/MEMORY.md b/module-memory/VI/MEMORY.md
index 5fee607..f6e0b69 100644
--- a/module-memory/VI/MEMORY.md
+++ b/module-memory/VI/MEMORY.md
@@ -315,3 +315,6 @@
 - ｜2026-12-27｜engineering/vi-fact-verification v1.90.0（r1645C）｜横向阅读 lateral reading=离开原站开新标签查来源/作者/机构/主张，而非留在原站 vertical reading；Wineburg & McGrew 2019 45 人（10 历史学家/10 职业 fact-checker/25 本科生）中 fact-checker 最快最准，学生易被 ACPeds 类 .org/专业外观骗｜证据：Stanford GSE V2 + Harvard GSE V15 + PMC7615324；落 references/r1645C_横向阅读LateralReading与SIFT.md §一
 - ｜2026-12-27｜engineering/vi-fact-verification v1.90.0（r1645C）｜SIFT 四步=Stop→Investigate the source→Find better coverage→Trace claims/quotes/media to original context；click restraint=先看搜索结果 URL/摘要/排序再点（首条不一定最权威、SEO 影响排序）；critical ignoring=对低质来源先不投入注意力（self-nudging、lateral reading、do-not-feed-trolls）｜证据：AFT V3 + LibreTexts V18 + UNLV V19 + LSU V21 + SNHU V22 + Kozyreva 2023；落 §一
 - ｜2026-12-27｜engineering/vi-fact-verification v1.90.0（r1645C）｜证据边界：V3 称 13 研究近 10,000 人、7 小时教学技巧使用×6/适当语境×5；V13 加拿大 N=2,278 CTRL-F、配对 316 vs 287、延迟 994 人增益维持；V26 意大利 N=2,288 约 19 分钟视频 COR 总效应不显著（ATE .0279，95%CI −.116~.172，p=.747），但自报 lateral reading 与准确率相关（β=.215）且中介仅 5.2%；判据=Stop→Investigate→Find→Trace，先看搜索结果再点，回原始材料；反模式=把 .org/专业外观当可信、只做 vertical reading、把一次视频当学会、用自信当效果；触发词=lateral reading、横向阅读、click restraint、SIFT、fact-checking、source credibility、critical ignoring｜证据：V3/V13/V26；落 §二/三/四
+- ｜2026-12-27｜engineering/vi-fact-verification v1.91.0（r1647C）｜GRIM test=整数数据（Likert/人数/百分比）均值必为 m/(n·k)；报告 x 有 d 位小数若不存在 m 使 round(m/(n·k),d)=x 即 GRIM-inconsistent；工具需 n、digits_x、items_averaged，默认接受 tie up/down｜证据：Brown & Heathers 2017（OpenAlex G19/Semantic Scholar G21）+ scrutiny vignette G2/G16；落 references/r1647C_GRIM检验均值不可能性.md §一
+- ｜2026-12-27｜engineering/vi-fact-verification v1.91.0（r1647C）｜Brown & Heathers 2017：260 篇→71 篇可测，36 篇≥1 个不一致均值、16 篇多个；索取 21 篇数据回应 9 篇，9 篇均确认报告错误、3 篇大改；5.27（n=43,k=1,d=2）不可能；连续数据 GRIM 无效；GRIMMER 查 SD、SPRITE 重建、DEBIT 查二元 SD｜证据：G19/G21 + G12 + scrutiny CRAN 手册 G17；落 §二
+- ｜2026-12-27｜engineering/vi-fact-verification v1.91.0（r1647C）｜判据=先验是整数量表/百分比→抄全 x、n、k、digits_x（保留尾随0）→scrutiny::grim 或 m±1 复算→输出 consistent/inconsistent/undetermined+原文位置；inconsistent 仅提示核实报告错误、不指控造假；反模式=把一致当真实、把不一致当造假、连续数据硬套；触发词=GRIM test、granularity-related inconsistency、不可能均值｜证据：G2/G7/G16/G17/G12；落 §三/四
-- 
2.34.1


```
