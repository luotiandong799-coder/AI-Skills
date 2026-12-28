# r1648 学习轮交接记录

- 轮号：r1648
- 日期：2026-12-27（UTC+8）
- 仓库：luotiandong799-coder/AI-Skills（本地 `/home/user/Doubao/chats/auto-learn/AI-Skills`）
- Commit：`e49fdb5caa0a6a41d250c21666c9113f74617418`
- Author: doubao <doubao@local>
- Subject: learn(r1648): CrashMonkey与RAG与属性失忆 3独点
- 改动规模：16 files changed, 353 insertions(+), 27 deletions(-)
- 模块：EI / RI / MI（上一轮 r1647=TI/DI/VI；按固定轮转取下一组）
- 推送：`git push origin main` 仅尝试 1 次，exit 128（`fatal: could not read Username for 'https://github.com': terminal prompts disabled`）；无 GitHub 写凭据，按要求停止，不重试、不强推。**待本机实例/WB 并入**。

## 改动文件清单

```
M	"00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
M	"00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
M	engineering/ei-reliability/SKILL.md
M	engineering/ei-reliability/references/knowledge-base.md
A	"engineering/ei-reliability/references/r1648A_CrashMonkey\346\234\211\347\225\214\351\273\221\347\233\222\345\264\251\346\272\203\346\265\213\350\257\225.md"
A	"memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1648_\344\270\211\350\275\256\345\256\236\346\213\211_EI_RI_MI_CrashMonkey\344\270\216\351\237\247\346\200\247\350\257\204\344\274\260\347\275\221\346\240\274\344\270\216\345\261\236\346\200\247\345\244\261\345\277\206.md"
M	meta/mi-memory/SKILL.md
M	meta/mi-memory/references/knowledge-base.md
A	"meta/mi-memory/references/r1648C_\345\261\236\346\200\247\345\244\261\345\277\206AttributeAmnesia.md"
M	meta/ri-retrospective/SKILL.md
M	meta/ri-retrospective/references/knowledge-base.md
A	"meta/ri-retrospective/references/r1648B_\351\237\247\346\200\247\350\257\204\344\274\260\347\275\221\346\240\274ResilienceAssessmentGrid.md"
M	"module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
M	module-memory/EI/MEMORY.md
M	module-memory/MI/MEMORY.md
M	module-memory/RI/MEMORY.md
```

## 收尾机检

| 检查 | 结果 |
|---|---|
| `python3 _tools/skill_gap_audit.py` | exit 0；126 个 SKILL.md，硬缺口 0，软告警 0；frontmatter/name/description/本地引用/重复标题/KB 同步通过 |
| `python3 _tools/module_classify.py --check` | exit 0；十三模块主标签 126 个 / 全库 126 个 SKILL.md |
| `python3 _tools/verify_skill_index.py` | exit 0；三表实时同步、版本准确、8类归档、description 非空、无旧路径，全部通过 |
| `python3 _tools/two_layer_audit.py --staged` | exit 0；扫描 7162 个 md，已拆自洽 3 个，HARD 0 / WARN 0 |
| `git diff --cached --check` | exit 0（提交前无空白错误） |

## 留痕全文

# 豆包学习轮 r1648 留痕（2026-12-27）· EI / RI / MI · 三轮实拉

- 轮号：**r1648**（上一轮 r1647；本轮 = r1647+1，续跑豆包自动学习 r 系列）
- 日期目录：`memory/co-learn/doubao/2026-12-27/`
- 触发：TaskID `19235033904642`（定时任务；用户原话「现在试试 然后把自动学习任务启动」——换号继承后恢复豆包侧自动学习）
- 仓库/HEAD：`/home/user/Doubao/chats/auto-learn/AI-Skills`，写前 `3270e9c`（`main`，r1647；本地领先 `origin/main` 17 个提交：r1642–r1647）
- 模块轮转：固定顺序 `TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI`（KI 论文域排除）；上一轮 r1647 为 TI/DI/VI，本轮取下一组 **EI / RI / MI**（r1646 已学 EI microreboot/ROC、RI AAR 四问、MI drawing effect，本轮换新主题）
- 预读：`00_做前预读_共学三方纪律.md`（本体）、`memory/co-learn/doubao/00_做前预读_指针.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_换号继承_先读我.md`、`memory/co-learn/doubao/2026-12-26/2026-12-26_豆包换号上下文继承包.md`、r1647 留痕
- 证据目录：`/home/user/Doubao/chats/auto-learn/r1648_sources/`（脚本、原始响应、提取文本、TSV 与判重基线；未入仓）

## 一、判重基线（写前）

- 扫描时点：`2026-12-27T16:41:17+08:00`；写前 HEAD `3270e9c`。
- 全库文本文件：**8,003** 个（`git ls-files` 后取 9 种扩展名且首 4KB 无 NUL）。
- 近 3 日留痕扫描：豆包 **73 / 29 / 17** 份，workbuddy **0 / 10 / 0** 份。
- 写前双键全库 `git grep -I -i -w -l -F` 结果：

| 模块 | 独点双键 A | 命中 | 独点双键 B | 命中 |
|---|---|---:|---|---:|
| EI | `CrashMonkey` | 0 | `bounded black-box crash testing` | 0 |
| RI | `Resilience Assessment Grid` | 0 | `韧性评估网格` | 0 |
| MI | `attribute amnesia` | 0 | `属性失忆` | 0 |

- 邻近/旁查边界：`四潜力` 4 处（§r897B 与 RI 模块记忆只讲 Hollnagel 四潜力概念，无 RAG 工具结构/39 focus/64 题/六档/不可汇总）；`Resilience Analysis Grid` 0；`source monitoring` 9 处（§r775A 来源监控/错误记忆，和属性失忆不同层）；`source amnesia` 0；`crash consistency` 0、`FSCQ` 0。

## 二、信源实拉表（逐站 URL / HTTP / 字节 / SHA1 前 12）

### 2.1 网页/PDF/API 实拉（47 次尝试；200×37、403×6、503×3、000×1；200 中弃用 3，可用 34、核心采用 33 条含 1 镜像 + R5 备用）

| ID | URL | HTTP | Bytes | SHA1 前12 | 判定/用途 |
|---|---|---:|---:|---|---|
| T_EI | https://www.usenix.org/system/files/osdi18-mohan.pdf | 200 | 963586 | `2fce5f616140` | 可用，已采用 |
| E2 | https://www.usenix.org/conference/osdi18/presentation/mohan | 200 | 37959 | `d77f4bfadd2c` | 可用，已采用 |
| E3 | https://utsaslab.github.io/crashmonkey/ | 200 | 22077 | `1722cc11e003` | 可用，已采用 |
| E4 | https://raw.githubusercontent.com/utsaslab/crashmonkey/master/README.md | 200 | 12489 | `5d8faf77cc63` | 可用，已采用 |
| E5 | https://github.com/utsaslab/crashmonkey | 200 | 307945 | `4907930b09a5` | 可用，已采用 |
| E6 | https://www.usenix.org/sites/default/files/conference/protected-files/vault19_slides_mohan.pdf | 200 | 2489308 | `fbf5998793ea` | 可用，已采用 |
| E7 | https://dl.acm.org/doi/pdf/10.1145/3320275 | 403 | 5261 | `6748e2e795a4` | 失败 403，未硬重试 |
| E8 | https://api.openalex.org/works/https://doi.org/10.1145/3320275 | 200 | 17376 | `61eb8147aaf3` | 可用，已采用 |
| E9 | https://api.crossref.org/works/10.1145/3320275 | 200 | 31361 | `6896b05cbea5` | 可用，已采用 |
| E10 | https://www.cs.utexas.edu/~vijay/papers/osdi18-crashmonkey.pdf | 503 | 98 | `9d435e55b549` | 失败 503，未硬重试 |
| R1 | https://erikhollnagel.com/ideas/resilience%20assessment%20grid.html | 200 | 400174 | `6ef409340aa3` | **弃用**：域名已变博彩垃圾页（BADAK178） |
| R2 | https://www.arpansa.gov.au/sites/default/files/documents/2026-11/ARPANSA-SUP-2567%20THOF%20Resilience%20Assessment%20Grid.pdf | 000 | 0 | `-` | 超时 000，弃用 |
| R3 | https://www.mdpi.com/2313-576X/6/4/51/htm | 200 | 492207 | `c66240142ea4` | 可用，已采用 |
| R4 | https://www.mdpi.com/2313-576X/6/4/51/pdf | 200 | 1843286 | `3242b523ece9` | 可用，已采用 |
| R5 | https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0239472 | 200 | 194410 | `95a4c480b823` | 可用（与 R6 同文备用，未单引） |
| R6 | https://pmc.ncbi.nlm.nih.gov/articles/PMC7505428/ | 200 | 203950 | `429c0cc1890d` | 可用，已采用 |
| R7 | https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0277289 | 200 | 194013 | `dc5883d04362` | 可用，已采用 |
| R8 | https://pmc.ncbi.nlm.nih.gov/articles/PMC9635744/ | 200 | 268066 | `305422d04f1e` | 可用，已采用 |
| R9 | https://resilienceroundup.com/issues/measuring-system-resilience-with-the-resilience-analysis-grid/ | 200 | 26223 | `87263e41f76d` | 可用，已采用 |
| R10 | https://onlinelibrary.wiley.com/doi/full/10.1111/wej.12539 | 403 | 5287 | `5fd23c51abc2` | 失败 403，未硬重试 |
| R11 | https://api.openalex.org/works/https://doi.org/10.1371/journal.pone.0277289 | 200 | 27181 | `77e3527ad403` | 可用，已采用 |
| R12 | https://api.crossref.org/works/10.1371/journal.pone.0277289 | 200 | 16635 | `d7f584ce426a` | 可用，已采用 |
| M1 | https://journals.sagepub.com/doi/full/10.1177/0956797617742158 | 503 | 91 | `24b9a495b95c` | 失败 503，未硬重试 |
| M2 | https://api.openalex.org/works/https://doi.org/10.1177/0956797617742158 | 200 | 22382 | `c550c5a45a8b` | 可用，已采用 |
| M3 | https://api.crossref.org/works/10.1177/0956797617742158 | 200 | 7283 | `5d341ed2423f` | 可用，已采用 |
| M4 | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1177/0956797617742158?fields=title,abstract,year,authors,venue,externalIds,openAccessPdf | 200 | 1917 | `f2a3eff96a00` | 可用，已采用 |
| M5 | https://psychologicalsciences.unimelb.edu.au/__data/assets/pdf_file/0005/3103367/2017ChenHowe.pdf | 403 | 5443 | `5d872d6bf4ab` | 失败 403，未硬重试 |
| M6 | https://www.unige.ch/fapse/PSY/persons/kerzel/reprints/born.puntiroli.jordan.kerzel.2019.pdf | 200 | 6171 | `ade3fa67d430` | **弃用**：返回 HTML 非 PDF |
| M7 | https://jov.arvojournals.org/article.aspx?articleid=2651746 | 403 | 919 | `a9c0d6793848` | 失败 403，未硬重试 |
| M8 | https://memlab.yale.edu/sites/default/files/files/1993_Johnson_Hashtroudi_Lindsay_PsychBull.pdf | 200 | 4911725 | `ce54917740b7` | **弃用**：扫描 PDF 仅 26 chars |
| M9 | https://api.openalex.org/works?search=attribute%20amnesia&per-page=10 | 200 | 197243 | `41285986da56` | 可用，已采用 |
| M10 | https://api.crossref.org/works?query.title=Amnesia%20for%20Object%20Attributes&rows=5 | 200 | 16478 | `f8328a951755` | 可用，已采用 |
| M11 | https://api.openalex.org/works?search=Is%20Source%20Information%20Automatically%20Available%20in%20Working%20Memory&per-page=5 | 200 | 112669 | `26a7b5e171cf` | 可用，已采用 |
| X1 | https://raw.githubusercontent.com/ResilienceEngineers/RAG/main/index.html | 200 | 41500 | `1362843ee8ef` | 可用，已采用 |
| X2 | https://resilienceengineers.github.io/RAG/ | 200 | 41500 | `1362843ee8ef` | 可用（X1 镜像同 SHA1） |
| X3 | https://api.openalex.org/works/https://doi.org/10.1037/xhp0000133 | 200 | 17299 | `9a0593ff0a9b` | 可用，已采用 |
| X4 | https://api.crossref.org/works/10.1037/xhp0000133 | 200 | 2379 | `4b1892853726` | 可用，已采用 |
| X5 | https://api.openalex.org/works/https://doi.org/10.1177/0956797614560648 | 200 | 15188 | `b54845ad7529` | 可用，已采用 |
| X6 | https://api.crossref.org/works/10.1177/0956797614560648 | 200 | 8998 | `8fedd91b4357` | 可用，已采用 |
| X7 | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1037/xhp0000133?fields=title,abstract,year,authors,venue,externalIds,openAccessPdf | 200 | 1013 | `9120bead5cbe` | 可用，已采用 |
| X8 | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1177/0956797614560648?fields=title,abstract,year,authors,venue,externalIds,openAccessPdf | 200 | 886 | `0a6552140528` | 可用，已采用 |
| X9 | https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=29442592&retmode=xml | 200 | 5278 | `0209530ccf93` | 可用，已采用 |
| X10 | https://peerj.com/articles/4016/ | 403 | 5175 | `53051008976b` | 失败 403，未硬重试 |
| X11 | https://pdfs.semanticscholar.org/87b7/479868689239febab0451886943562194434.pdf | 200 | 450497 | `87b747986868` | 可用，已采用 |
| X12 | https://www.nature.com/articles/s41598-023-41642-z.pdf | 503 | 8739 | `6abed1a48ae1` | 失败 503，未硬重试 |
| X13 | https://www.psychologytoday.com/ie/blog/illusions-delusions-and-reality/202006/instant-amnesia | 403 | 548 | `0004d4f82b54` | 失败 403，未硬重试 |
| X14 | https://osf.io/z83xd/download | 200 | 289024 | `0fb15dabaabb` | 可用，已采用 |

- 小结：`200×37` 中 R1 域名被占成博彩垃圾页、M6 非 PDF、M8 扫描 PDF 仅 26 chars，均**弃用不采信**；R5 与 R6 同文备用、X2 为 X1 镜像（同 SHA1），其余 200 均可用。所有失败源未硬重试。

### 2.2 GitHub Search（所有学习的根本；9/9 HTTP 200）

| ID | Query | HTTP | Bytes | SHA1 前12 | 总仓数 | Top 结果（节选） |
|---|---|---:|---:|---|---:|---|
| G1 | `CrashMonkey` | 200 | 55782 | `879b4dfce00d` | 11 | vigossjjj/CrashMonkey4IOS ★343 MIT / iOS Monkey Test Tool. ; utsaslab/crashmonkey ★211 Apache-2.0 / CrashMonkey: tools for testing file-system reliability (OSDI 18) ; mokemokechicken/CrashMonkey ★200 MIT / Monkey Test Tool For iOS ; DoctorQ |
| G2 | `crash consistency file system testing` | 200 | 173563 | `9b1a763330c6` | 7 | klonnet23/helloy-word ★97 None /     {   "releases": {     "2.0.4": [       "[Fixed] Refresh for Enterprise repositories di ; sbu-fsl/CM-IOCov ★2 Apache-2.0 / CM-IOCov: Enhancing Input Coverage in CrashMonkey for File System Crash-Consisten |
| G3 | `bounded black-box crash testing` | 200 | 55 | `119407a3b745` | 0 |  |
| G4 | `resilience assessment grid` | 200 | 33550 | `02c7d113f743` | 5 | BhavyaVerma123/SmartGridResilience_Cloud_Project_2026 ★0 NOASSERTION / Cloud resilience assessment framework for smart powergrid systems using multi agent artifi ; ResilienceEngineers/RAG ★0 None / Resilience Assessment Grid - Hollnagel ; S |
| G5 | `resilience analysis grid` | 200 | 58985 | `eed49759a9e3` | 29 | Ali-Marandi/grid-resilience ★108 MIT / Graph-based N-1 resilience analysis for small power networks. ; Roberock/Heat_and_Electric_powerNetwork ★18 None / Heat and electric grid simulation and resilience analysis ; emliang/Heat-Analysis ★5 C |
| G6 | `resilience engineering questionnaire` | 200 | 55 | `119407a3b745` | 0 |  |
| G7 | `attribute amnesia` | 200 | 11536 | `dac6b4410cd3` | 2 | Lixeeone/Asymmetric-Attribute-Amnesia-Simulation ★0 MIT / In silico lesion study on asymmetric attribute amnesia: Simulating feature binding dynamic ; PALM-Lab/AA_demo ★0 None / Demo of the attribute amnesia effect, based on Chen and Wyble  |
| G8 | `attribute amnesia psychology` | 200 | 55 | `119407a3b745` | 0 |  |
| G9 | `working memory surprise test` | 200 | 163724 | `c17a1745eee7` | 2 | klonnet23/helloy-word ★97 None /     {   "releases": {     "2.0.4": [       "[Fixed] Refresh for Enterprise repositories di ; VinayakVasisht/the-prodigal-son-inspiration- ★9 None / On Friday, August 23, 1912, four-year-old Bobby Dunbar alon |

### 2.3 GitHub 同类仓库抓取（29 次尝试：200×15、403×10、404×4；唯一内容=6 个仓库页 + 5 个 README + 2 个 readme-meta）

| 组 | 类型 | URL | HTTP | Bytes | SHA1 前12 |
|---|---|---|---:|---:|---|
| GH3 | readme | https://raw.githubusercontent.com/lluchs/suvi/main/README.md | 200 | 1308 | `d016ecc3268b` |
| GH5 | readme | https://raw.githubusercontent.com/PALM-Lab/AA_demo/main/README.md | 200 | 119 | `c63ae710451f` |
| GH1 | page | https://github.com/utsaslab/crashmonkey | 200 | 307946 | `9d5d8388dd4b` |
| GH1 | raw-master | https://raw.githubusercontent.com/utsaslab/crashmonkey/master/README.md | 200 | 12489 | `5d8faf77cc63` |
| GH2 | page | https://github.com/sbu-fsl/CM-IOCov | 200 | 259628 | `1f54db23f33e` |
| GH2 | raw-master | https://raw.githubusercontent.com/sbu-fsl/CM-IOCov/master/README.md | 200 | 3508 | `5f8a7d862713` |
| GH3 | page | https://github.com/lluchs/suvi | 200 | 247174 | `af24368ff6b6` |
| GH3 | raw-main | https://raw.githubusercontent.com/lluchs/suvi/main/README.md | 200 | 1308 | `d016ecc3268b` |
| GH4 | page | https://github.com/ResilienceEngineers/RAG | 200 | 175810 | `cac3f37930f7` |
| GH5 | page | https://github.com/PALM-Lab/AA_demo | 200 | 190035 | `c3e1d871f675` |
| GH5 | raw-main | https://raw.githubusercontent.com/PALM-Lab/AA_demo/main/README.md | 200 | 119 | `c63ae710451f` |
| GH6 | page | https://github.com/Lixeeone/Asymmetric-Attribute-Amnesia-Simulation | 200 | 206548 | `aab2e307a80a` |
| GH6 | raw-main | https://raw.githubusercontent.com/Lixeeone/Asymmetric-Attribute-Amnesia-Simulation/main/README.md | 200 | 659 | `c00e238759a8` |

- 唯一仓库 6 个：`utsaslab/crashmonkey`（★211 Apache-2.0，支持 ext2/3/4、xfs、F2FS、btrfs，已测内核 3.12–5.6，FSCQ/Yxv6）、`sbu-fsl/CM-IOCov`（★2 Apache-2.0，CrashMonkey 输入覆盖扩展，SYSTOR 2025，分支支持 Linux 5.6/6.12）、`lluchs/suvi`（★0，面向 PM 文件系统，Nix，trace/replay/atomicity 检查）、`ResilienceEngineers/RAG`（★0，单 `index.html`，四潜力各 5 focus=20 focus 简化演示）、`PALM-Lab/AA_demo`（★0，jsPsych 复现 Chen & Wyble 2016）、`Lixeeone/Asymmetric-Attribute-Amnesia-Simulation`（★0 MIT，in silico lesion / CLIP+DINO）。GitHub API repo 元数据 403（rate limit），未硬重试。

## 三、深挖来源与证据

### EI · CrashMonkey 与 B³ 有界黑盒崩溃一致性测试

- **E1（Mohan et al., OSDI 2018）**：B³=不改文件系统代码、有界黑盒崩溃一致性测试；只在 fsync/fdatasync/sync 后崩，不测系统调用中途崩溃与 IO 重排；sound but incomplete。作者研究 26 个近 5 年 Linux 崩溃一致性 bug：24/26 可用 ≤3 个核心操作复现，全部来自 fsync 类调用后的崩溃；xfstests 482 个正确性测试中仅 26 个（5%）是崩溃一致性测试。
- **E1 工具链与边界（Table 3）**：ACE 边界=最多 3 个核心操作、2 个目录深度 2、每目录 2 个唯一文件、写入覆盖文件 start/middle/end+append、从干净 100MB 镜像开始；CrashMonkey profile 记录块 IO+checkpoint（持久化点），COW 内存块设备构造崩溃快照与 oracle，AutoChecker 比较恢复后的已持久化文件/目录内容与元数据；无需手写 checker，fsck 慢且可能漏数据丢失。
- **E1 结果**：复现 24/26 已知 bug（跨 7 个内核版本、3 个 FS）；发现 **10 个新 bug**（btrfs 8 + F2FS 2；7 个自 2014/kernel 3.13 已存在；4 个已提交补丁）+ 在 verified FSCQ 找到 1 个 fdatasync 绑定 bug；seq-1 也发现 3 个新 bug；典型 btrfs rename 原子性 bug 需对无关 sibling 文件 fsync 才触发；3.37M workloads（seq-1 300、seq-2 254K、seq-3-data 120K、seq-3-metadata 1.5M、seq-3-nested 1.5M）在 65 台物理机约 2 天、2,866 机分钟；端到端 4.6s 出报告、构造 crash state 20ms、检查 20ms；平均内存 20.12MB、每负载 480KB。
- **E4/E5/E6**：README 确认 328 个预生成 seq-1 负载、单机 btrfs 100MB 约 12 分钟；Vault'19 slides 另述 780 VM 并行时 seq-3 全量约 15 天，并列出 rename 原子性、已持久化文件消失、目录项丢失、块丢失等后果。限制=需要 root/内核模块/VM；黑盒只给可复现工作负载，不定位代码行；假设 journaling/COW 核心机制正常；不测未显式持久化但等待后丢失的文件。

### RI · Resilience Assessment Grid（RAG）韧性评估网格

- **R3/R4（Klockner & Meredith 2020，Safety 6(4):51）**：RAG=Hollnagel Safety-II 四潜力（Respond / Monitor / Learn / Anticipate）的开放结构化问卷，旧名 Resilience Analysis Grid；通用版 **39 focus、64 题**；六档 Excellent/Satisfactory/Acceptable/Unacceptable/Deficient/Missing；五步开发法=形成性/诊断性问题→建组织功能模型映射四潜力→子集测试（无需全员）→每轮同一批人→纵向长期评估。试点：澳洲大型道路运输公司 3 个 depot、中层管理与主管、26 份发放 15 份回收（57.7%）、29 题（改编自 Hollnagel 书）、Yes/No/Unknown、雷达图。
- **R7/R8（PLOS ONE 2022 / PMC9635744，医疗 RAG scoping review）**：多数研究用定性方法或文献综述；仅 **4 项**研究用定量问卷，其中 3 项还做访谈；题目数在四潜力间常失衡（例 23 vs 6 vs 5 vs 3）；没有明确方法规定如何定义与评分答案；题目求平均聚合被指有问题；RAG 不规定四潜力权重。
- **R6（PMC7505428，ED-RAG）**：急诊适配版问卷约 2 小时/份；雷达图 foci/潜力顺序会影响面积，从而影响潜力分与系统分；无公认优秀/满意等阈值定义；RAG 不是系统能力的绝对评级，只是支持比较不同潜力轮廓的相对评估，且是特定条件下的快照，必须多次重复。
- **R9（Resilience Roundup 评述）**：Hollnagel 警告不要聚合成单一数字（问题未加权、档位间距不等）；RAG 本身是一种持续 monitoring，需连续问、跨层级/多视角；问题照文档写会滑成“文档写得好不好”的代理；结果不会自动告诉你该做什么干预，建议先访谈开发问题，再与参与者讨论结果。GitHub 实现 `ResilienceEngineers/RAG` 仅 20 focus 简化演示（见 §2.3），不可当完整量表。

### MI · Attribute Amnesia 属性失忆

- **X11（Chen & Howe 2017, PeerJ 5:e4016，PDF 全文）**：四个实验；属性失忆在熟悉颜色（p<.001）与重复动物（p=.001）上出现，在独特/新颖动物上大幅减弱/可能消除（p=.02）；Table 1：Exp1 颜色意外题 48%（10/21）、控制 1 100%，位置 0.76；Exp2 重复动物 45%（10/22）、控制 1 91%，位置 0.86；作者结论“novel stimuli greatly reduced AA”。
- **X14（Chen, Carlson & Wyble 2018, Psychological Science，OSF 预印本）**：实验 1 两组各 20 名 Penn State 本科生；先反复报告颜色词墨水颜色的一致性，意外题问墨水颜色；不一致组错误 **40%（8/20）** vs 一致组 **10%（2/20）**，χ²(1,N=40)=4.800，p=.028，φ=.35；8 名错报者中 6 名（75%）把来源归错；pre-surprise 错 2–3%，control 约 5% 或更低。结论：来源格式信息常未自发存入工作记忆，source amnesia 可起于编码缺失而非长时遗忘。
- **M2/X3–X8/X9**：Chen & Wyble 2015（Psych Science 26:203–210，DOI 10.1177/0956797614560648）与 2016（JEP:HPP 42:225–234，DOI 10.1037/xhp0000133，PMID 26348066）元数据核对；2016 机制=attribute amnesia 反映注意信息的记忆巩固缺失；强制把关键属性保持几百毫秒（约 100ms）可大幅减弱/消除；位置信息对视觉属性较特殊、不易 AA。GitHub 同类见 §2.3。

## 四、本轮独点（3 模块 × 各 1 条，双键均 0 命中）

1. **EI · r1648A · CrashMonkey 与 B³ 有界黑盒崩溃一致性测试**：不改文件系统代码，在有限空间穷举 1–3 个核心操作负载，只在 fsync/fdatasync/sync 持久化点后崩；CrashMonkey 记录块 IO+checkpoint→COW 块设备做崩溃快照与 oracle→AutoChecker 比对已持久化文件/元数据，ACE 自动生成负载并补依赖。证据：5 年 26 个 Linux 崩溃 bug 中 24 个可用 ≤3 操作复现（xfstests 482 项仅 26=5% 崩溃一致性）；复现 24/26、跨 7 内核版本；新发现 10 个 bug（btrfs 8/F2FS 2，7 个自 2014，4 个补丁）+ FSCQ 1 个；3.37M 负载/2 天/65 机/2866 机分钟/4.6s 出报告。判据=列持久化点→逐点注入崩溃→oracle 对照文件内容与元数据→保留小型确定性回归；边界=sound but incomplete、不崩系统调用中途/不重排 IO、假设 journal/COW 核心正确、不测未显式持久化的迟到丢失、黑盒不定位代码行；反模式=拿 fsync 成功/xfstests 全绿/fsck 通过当崩溃一致性证明。提升层=工具+工作流+可复用 Skill；触发词=CrashMonkey、B³、bounded black-box crash testing、crash consistency、崩溃一致性、fsync crash point、AutoChecker、ACE、rename atomicity、xfstests、FSCQ。来源：E1/E2/E3/E4/E5/E6/E8/E9 + GH 同类。落地 `engineering/ei-reliability` v3.99.0（全文 `references/r1648A_CrashMonkey有界黑盒崩溃测试.md`）。
2. **RI · r1648B · Resilience Assessment Grid（RAG）韧性评估网格**：Hollnagel Safety-II 四潜力问卷（Respond/Monitor/Learn/Anticipate）；通用版 39 focus/64 题；六档 Excellent/Satisfactory/Acceptable/Unacceptable/Deficient/Missing；五步开发法=形成性问题→功能映射→子集测试→同批人复测→纵向评估；试点 29 题/26 发 15 回（57.7%）。边界=医疗 scoping review 仅 4 项定量问卷（3 项加访谈）；题目数失衡例 23/6/5/3；无明确评分法、无权重、求平均聚合有问题；ED-RAG 五档约 2h/份；雷达顺序影响面积；无标准阈值；RAG 非绝对评级、仅相对轮廓快照需重复。判据=四潜力分开出题+访谈定题；同批子集纵向；报原始分布/缺失率；用雷达轮廓不压单一总分；若加权须先声明并做敏感性；结果带回参与者讨论转 2–3 行动；反模式=单次快照/压总分/换样本/照搬题目/文档代理/合规审计；与 §r897B 四潜力概念分工。提升层=工作流+可复用 Skill+工具；触发词=Resilience Assessment Grid、Resilience Analysis Grid、RAG、韧性评估网格、四潜力、respond/monitor/learn/anticipate、Safety-II、Hollnagel、radar profile。来源：R3/R4/R6/R7/R8/R9/R11/R12 + GitHub。落地 `meta/ri-retrospective` v2.73.0（全文 `references/r1648B_韧性评估网格ResilienceAssessmentGrid.md`）。
3. **MI · r1648C · Attribute Amnesia 属性失忆**：刚注意并使用过的属性在意外测验中报告不出；是未巩固进工作记忆，不是没看见或事后遗忘；位置属性较特权（意外题 0.76 vs 颜色 0.48）；2016 实验强制保持关键属性几百毫秒可大幅减弱/消除。证据：PeerJ 2017 熟悉颜色 p<.001、重复动物 p=.001，独特动物 p=.02 大幅减弱；2018 来源信息实验每组 20 人，不一致组错误 40%（8/20）vs 一致组 10%（2/20），χ²=4.800 p=.028，错报者 75%（6/8）来源归错；来源格式常未自动存入工作记忆。判据=写时存 provenance（URL/文件/工具/会话/时间/引用片段或 hash）与内容分字段；来源缺失标 unverified；用意外来源测验审计；内容/来源/时间/会话等属性分开存；注意≠存储；边界=来源记录≠内容真实，与 §r775A 来源监控分工；反模式=从摘要反推来源/拿置信当来源完整。提升层=工作流+可复用 Skill+工具；触发词=attribute amnesia、属性失忆、source amnesia、source memory、来源信息、provenance、surprise test、working memory。来源：X11/X14/M2/M3/M4/M9–M11/X3–X9 + GitHub。落地 `meta/mi-memory` v1.21.0（全文 `references/r1648C_属性失忆AttributeAmnesia.md`）。

## 五、收尾机检（commit 前）

| 检查 | 命令 | 退出码 | 结果 |
|---|---|---:|---|
| 技能缺口审计 | `python3 _tools/skill_gap_audit.py` | 0 | 126 个 SKILL.md；硬缺口 0 / 软告警 0；frontmatter/name/description/本地引用/重复标题/KB 同步通过 |
| 十三模块分类 | `python3 _tools/module_classify.py --check` | 0 | 十三模块主标签 126 个 / 全库 126 个 SKILL.md |
| 技能索引 | `python3 _tools/verify_skill_index.py` | 0 | 三表实时同步、版本准确、8 类归档、description 非空、无旧路径；全部通过 |
| 两层索引审计（staged） | `python3 _tools/two_layer_audit.py --staged` | 0 | 扫描 7162 个 md · 已拆自洽 3 个 · HARD 0 · WARN 0 |
| 空白错误检查 | `git diff --cached --check` | 0 | 通过 |

- 新条目版本：`engineering/ei-reliability` 3.98.0 → **3.99.0**；`meta/ri-retrospective` 2.72.0 → **2.73.0**；`meta/mi-memory` 1.20.0 → **1.21.0**。
- SKILL.md 行数：EI **500**（加 5 行路由、删 5 空行，无旧正文丢失）；RI **500**（加 5 行路由、删 4 空行，无旧正文丢失）；MI **500**（加 5 行路由、删 4 空行，无旧正文丢失）。
- 写前 6 个双键均 0 命中（见 §一）；写后仅本轮新增文件包含这些键，不构成旧库重复。
- 精确暂存：仅 `git add` 本轮 16 个改动/新增文件（不 `git add -A`）；commit 使用 `user.name=doubao`、`user.email=doubao@local`，message `learn(r1648): CrashMonkey与RAG与属性失忆 3独点`。
- 推送：`git push origin main` 按纪律只试 1 次；若失败即停、不重试、不强推，`r1648.patch` 与 `r1648_record.md` 待本机实例/WB 并入（执行结果以最终记录为准）。

## git format-patch -1 --stdout

```diff
From e49fdb5caa0a6a41d250c21666c9113f74617418 Mon Sep 17 00:00:00 2001
From: doubao <doubao@local>
Date: Sun, 27 Dec 2026 16:47:59 +0800
Subject: [PATCH] =?UTF-8?q?learn(r1648):=20CrashMonkey=E4=B8=8ERAG?=
 =?UTF-8?q?=E4=B8=8E=E5=B1=9E=E6=80=A7=E5=A4=B1=E5=BF=86=203=E7=8B=AC?=
 =?UTF-8?q?=E7=82=B9?=
MIME-Version: 1.0
Content-Type: text/plain; charset=UTF-8
Content-Transfer-Encoding: 8bit

---
 ...11\346\226\271\347\272\252\345\276\213.md" |   6 +-
 ...\346\234\211AI\345\205\245\345\217\243.md" |  10 +-
 engineering/ei-reliability/SKILL.md           |  12 +-
 .../references/knowledge-base.md              |   2 +
 ...51\346\272\203\346\265\213\350\257\225.md" |  54 ++++++
 ...36\346\200\247\345\244\261\345\277\206.md" | 158 ++++++++++++++++++
 meta/mi-memory/SKILL.md                       |  11 +-
 meta/mi-memory/references/knowledge-base.md   |   2 +
 ...45\244\261\345\277\206AttributeAmnesia.md" |  47 ++++++
 meta/ri-retrospective/SKILL.md                |  11 +-
 .../references/knowledge-base.md              |   2 +
 ...21\346\240\274ResilienceAssessmentGrid.md" |  50 ++++++
 ...06\347\261\273\346\200\273\350\241\250.md" |   6 +-
 module-memory/EI/MEMORY.md                    |   3 +
 module-memory/MI/MEMORY.md                    |   3 +
 module-memory/RI/MEMORY.md                    |   3 +
 16 files changed, 353 insertions(+), 27 deletions(-)
 create mode 100644 "engineering/ei-reliability/references/r1648A_CrashMonkey\346\234\211\347\225\214\351\273\221\347\233\222\345\264\251\346\272\203\346\265\213\350\257\225.md"
 create mode 100644 "memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1648_\344\270\211\350\275\256\345\256\236\346\213\211_EI_RI_MI_CrashMonkey\344\270\216\351\237\247\346\200\247\350\257\204\344\274\260\347\275\221\346\240\274\344\270\216\345\261\236\346\200\247\345\244\261\345\277\206.md"
 create mode 100644 "meta/mi-memory/references/r1648C_\345\261\236\346\200\247\345\244\261\345\277\206AttributeAmnesia.md"
 create mode 100644 "meta/ri-retrospective/references/r1648B_\351\237\247\346\200\247\350\257\204\344\274\260\347\275\221\346\240\274ResilienceAssessmentGrid.md"

diff --git "a/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md" "b/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
index 3315cc9..51e12fd 100644
--- "a/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
+++ "b/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
@@ -129,7 +129,7 @@
 | 1.18.37 | `engineering/agent-event-wiring/SKILL.md` |
 | 1.2.5 | `engineering/data-insight-analysis/SKILL.md` |
 | 2.2.1 | `engineering/distill-cat/SKILL.md` |
-| 3.98.0 | `engineering/ei-reliability/SKILL.md` |
+| 3.99.0 | `engineering/ei-reliability/SKILL.md` |
 | 1.12.0 | `engineering/execution-intelligence/SKILL.md` |
 | 1.12.2 | `engineering/improve-codebase-architecture/SKILL.md` |
 | 2.8.0 | `engineering/multimodal-intelligence/SKILL.md` |
@@ -162,11 +162,11 @@
 | 1.60.0 | `meta/di-decision-tradeoff/SKILL.md` |
 | 1.0.9 | `meta/doc-for-agents/SKILL.md` |
 | 1.22.13 | `meta/knowledge-governance/SKILL.md` |
-| 1.20.0 | `meta/mi-memory/SKILL.md` |
+| 1.21.0 | `meta/mi-memory/SKILL.md` |
 | 1.83.0 | `meta/pdi-forecasting/SKILL.md` |
 | 1.21.8 | `meta/personal-ai-employees/SKILL.md` |
 | 3.5.2 | `meta/personal-ai-os/SKILL.md` |
-| 2.72.0 | `meta/ri-retrospective/SKILL.md` |
+| 2.73.0 | `meta/ri-retrospective/SKILL.md` |
 | 1.0.0 | `meta/shendeng-psychology/SKILL.md` |
 | 1.15.18 | `meta/skill-hardline-and-curator/SKILL.md` |
 | 1.0.0 | `meta/thinking-model-router/SKILL.md` |
diff --git "a/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md" "b/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
index f387adf..f08ba45 100644
--- "a/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
+++ "b/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
@@ -49,9 +49,9 @@
 | --- | --- | --- | --- |
 | `agent/` | 4 | 跨 agent 协作 / 拷问 / 提示词库 / 输入原则 | `agent/agent-guild` 1.215.19 · `agent/ai-input-enhancement` 1.6.0 · `agent/grill-me` 1.6.1 · `agent/prompt-library-40` 1.0.0 |
 | `defaults/` | 6 | 默认长期开启 / 上下文与存储审计 / 事件工作流 | `defaults/ci-context` 2.32.0 · `defaults/wb-context-compressor` 4.111.3 · `defaults/wb-flow-automation` 1.32.18 · `defaults/wb-max-token-saver` 1.237.5 · `defaults/wb-ponytail` 1.118.3 · `defaults/wb-storage-audit` 1.17.44 |
-| `engineering/` | 33 | 工程方法（调试 / 规格 / 验证 / 评审门 / 发布 / 技能工程 / QA / 教学 / 蒸馏 / 架构 / 工单） | `engineering/agent-capability-assembly` 1.48.26 · `engineering/agent-event-wiring` 1.18.37 · `engineering/data-insight-analysis` 1.2.5 · `engineering/distill-cat` 2.2.1 · `engineering/ei-reliability` 3.98.0 · `engineering/execution-intelligence` 1.12.0 · `engineering/improve-codebase-architecture` 1.12.2 · `engineering/multimodal-intelligence` 2.8.0 · `engineering/pi-perception` 1.28.0 · `engineering/to-tickets` 1.3.1 · `engineering/vi-fact-verification` 1.91.0 · `engineering/wb-agent-evaluation` 1.287.11 · `engineering/wb-agent-native-cli` 1.17.18 · `engineering/wb-artifact-verification` 2.607.4 · `engineering/wb-code-review` 1.17.8 · `engineering/wb-debug-loop` 1.471.16 · `engineering/wb-doc-file-intel` 1.24.6 · `engineering/wb-execute-discipline` 1.562.16 · `engineering/wb-harness-audit` 1.28.2 · `engineering/wb-instruction-prior` 1.15.9 · `engineering/wb-job-search` 1.4.1 · `engineering/wb-questionnaire` 1.0.0 · `engineering/wb-release-maintain` 1.225.7 · `engineering/wb-review-gate` 1.4.54 · `engineering/wb-skill-authoring` 1.544.1 · `engineering/wb-skill-sync` 1.1.23 · `engineering/wb-spec-driven` 1.178.4 · `engineering/wb-subagent-delegation` 2.85.9 · `engineering/wb-tdd` 1.6.8 · `engineering/wb-teaching` 1.6.0 · `engineering/wb-ui-visual-qa` 1.41.6 · `engineering/wb-workspace-architecture` 1.19.2 · `engineering/wb-xlsx-delivery` 1.23.4 |
+| `engineering/` | 33 | 工程方法（调试 / 规格 / 验证 / 评审门 / 发布 / 技能工程 / QA / 教学 / 蒸馏 / 架构 / 工单） | `engineering/agent-capability-assembly` 1.48.26 · `engineering/agent-event-wiring` 1.18.37 · `engineering/data-insight-analysis` 1.2.5 · `engineering/distill-cat` 2.2.1 · `engineering/ei-reliability` 3.99.0 · `engineering/execution-intelligence` 1.12.0 · `engineering/improve-codebase-architecture` 1.12.2 · `engineering/multimodal-intelligence` 2.8.0 · `engineering/pi-perception` 1.28.0 · `engineering/to-tickets` 1.3.1 · `engineering/vi-fact-verification` 1.91.0 · `engineering/wb-agent-evaluation` 1.287.11 · `engineering/wb-agent-native-cli` 1.17.18 · `engineering/wb-artifact-verification` 2.607.4 · `engineering/wb-code-review` 1.17.8 · `engineering/wb-debug-loop` 1.471.16 · `engineering/wb-doc-file-intel` 1.24.6 · `engineering/wb-execute-discipline` 1.562.16 · `engineering/wb-harness-audit` 1.28.2 · `engineering/wb-instruction-prior` 1.15.9 · `engineering/wb-job-search` 1.4.1 · `engineering/wb-questionnaire` 1.0.0 · `engineering/wb-release-maintain` 1.225.7 · `engineering/wb-review-gate` 1.4.54 · `engineering/wb-skill-authoring` 1.544.1 · `engineering/wb-skill-sync` 1.1.23 · `engineering/wb-spec-driven` 1.178.4 · `engineering/wb-subagent-delegation` 2.85.9 · `engineering/wb-tdd` 1.6.8 · `engineering/wb-teaching` 1.6.0 · `engineering/wb-ui-visual-qa` 1.41.6 · `engineering/wb-workspace-architecture` 1.19.2 · `engineering/wb-xlsx-delivery` 1.23.4 |
 | `media/` | 9 | 图像 / 音视频 / 生图 / 取证 / 科研绘图 / 可编辑 PPT 与 Visio | `media/image-processor` 1.1.0 · `media/image-to-editable-pptx` 1.0.1 · `media/pi-audio` 1.11.0 · `media/rg-ffmpeg-tools` 1.9.1 · `media/scientific-figure-plotting` 1.2.0 · `media/visio-image-rebuilder` 1.2.0 · `media/wb-media-forensics` 1.6.1 · `media/wb-ppt-production` 1.22.2 · `media/wb-visual-gen` 1.50.1 |
-| `meta/` | 13 | 仓库元信息 / 治理 / 进化 / 推理 / 决策 / 预测 / 心理洞察 | `meta/agent-evolution` 2.46.0 · `meta/di-decision-tradeoff` 1.60.0 · `meta/doc-for-agents` 1.0.9 · `meta/knowledge-governance` 1.22.13 · `meta/mi-memory` 1.20.0 · `meta/pdi-forecasting` 1.83.0 · `meta/personal-ai-employees` 1.21.8 · `meta/personal-ai-os` 3.5.2 · `meta/ri-retrospective` 2.72.0 · `meta/shendeng-psychology` 1.0.0 · `meta/skill-hardline-and-curator` 1.15.18 · `meta/thinking-model-router` 1.0.0 · `meta/ti-critical-reasoning` 2.29.0 |
+| `meta/` | 13 | 仓库元信息 / 治理 / 进化 / 推理 / 决策 / 预测 / 心理洞察 | `meta/agent-evolution` 2.46.0 · `meta/di-decision-tradeoff` 1.60.0 · `meta/doc-for-agents` 1.0.9 · `meta/knowledge-governance` 1.22.13 · `meta/mi-memory` 1.21.0 · `meta/pdi-forecasting` 1.83.0 · `meta/personal-ai-employees` 1.21.8 · `meta/personal-ai-os` 3.5.2 · `meta/ri-retrospective` 2.73.0 · `meta/shendeng-psychology` 1.0.0 · `meta/skill-hardline-and-curator` 1.15.18 · `meta/thinking-model-router` 1.0.0 · `meta/ti-critical-reasoning` 2.29.0 |
 | `research/` | 12 | 调研 / 平台检索 / 知网全流程 / 单篇精读 / 知识图谱 / 实验设计 | `research/agent-reach` 1.6.3 · `research/bailian-mcp` 1.1.1 · `research/citation-fabrication-guard` 1.1.2 · `research/cnki-researcher` 2.0.0 · `research/ki-knowledge-graph` 1.1.7 · `research/last30days-cn` 3.4.0-cn · `research/local-semantic-search` 1.15.2 · `research/paper-close-reading` 1.0.0 · `research/user-centric-research` 1.0.1 · `research/wb-experiment-design` 1.7.4 · `research/wb-hv-research` 1.0.0 · `research/web-scrape` 1.1.13 |
 | `system/` | 32 | 系统 / 文件 / GitHub / 浏览器与 Windows 自动化 / 微信通道 / 安全治理 | `system/automation-delivery-contract` 1.40.34 · `system/browser-automation` 2.9.10 · `system/bsk-drive-logged-in-browser` 1.4.0 · `system/computer-use-windows` 1.2.2 · `system/credential-scoping` 1.23.53 · `system/edge-pwa-shortcut` 1.0.0 · `system/file-semantic-filing` 1.0.2 · `system/gateway-hardening` 1.18.43 · `system/git-repo-recovery` 1.2.3 · `system/github` 1.0.0 · `system/github-ssh-over-443` 1.2.1 · `system/harness-decision-reuse` 1.7.7 · `system/local-file-dedup` 1.2.0 · `system/mcp-builder` 1.92.5 · `system/plugin-market-triage` 1.18.18 · `system/powershell-windows-cli` 1.3.0 · `system/prompt-surface` 1.5.47 · `system/remote-desktop-access` 1.1.1 · `system/remote-exec-world` 1.10.28 · `system/rule-gate-authoring` 1.23.34 · `system/session-context-audit` 1.23.5 · `system/si-safety` 1.68.6 · `system/skills-security-check` 1.0.3 · `system/smart-message-autoreply` 1.10.8 · `system/wb-tool-governance` 1.23.25 · `system/wechat-desktop-claw-automatic-control` 1.1.2 · `system/win-native-app-automation` 1.3.2 · `system/windows-agent-workstation` 1.2.3 · `system/windows-automation` 1.1.0 · `system/windows-migrate-to-d-via-junction` 1.0.0 · `system/windows-ops-experience` 1.0.2 · `system/workbuddy-claw-wechat-send` 1.0.1 |
 | `writing/` | 17 | 写作 / 文档 / 去 AI 味 / 简历 / 采购 / 合同 / 供应链本科论文 | `writing/academic-deai-polish` 2.3.0 · `writing/academic-humanizer-zh` 1.0.1 · `writing/aigc-reduce` 1.0.3 · `writing/caigou-procurement` 2.15.2 · `writing/cangjie-skill` 2.5.4 · `writing/career-ops-resume` 1.0.0 · `writing/contract-clause-review` 1.0.0 · `writing/defensive-writing-audit` 1.1.1 · `writing/humanizer-zh` 1.7.0 · `writing/resume-ai-help` 2.1.0 · `writing/supply-chain-thesis-master` 1.8.0 · `writing/thesis-logic` 2.0.0 · `writing/visual-report-html` 1.5.4 · `writing/wb-content-origin` 1.1.0 · `writing/wb-doc-writing` 1.64.4 · `writing/wb-outreach` 1.3.0 · `writing/workplace-expression` 1.0.0 |
@@ -89,7 +89,7 @@
 | 1.18.37 | `engineering/agent-event-wiring/SKILL.md` |
 | 1.2.5 | `engineering/data-insight-analysis/SKILL.md` |
 | 2.2.1 | `engineering/distill-cat/SKILL.md` |
-| 3.98.0 | `engineering/ei-reliability/SKILL.md` |
+| 3.99.0 | `engineering/ei-reliability/SKILL.md` |
 | 1.12.0 | `engineering/execution-intelligence/SKILL.md` |
 | 1.12.2 | `engineering/improve-codebase-architecture/SKILL.md` |
 | 2.8.0 | `engineering/multimodal-intelligence/SKILL.md` |
@@ -122,11 +122,11 @@
 | 1.60.0 | `meta/di-decision-tradeoff/SKILL.md` |
 | 1.0.9 | `meta/doc-for-agents/SKILL.md` |
 | 1.22.13 | `meta/knowledge-governance/SKILL.md` |
-| 1.20.0 | `meta/mi-memory/SKILL.md` |
+| 1.21.0 | `meta/mi-memory/SKILL.md` |
 | 1.83.0 | `meta/pdi-forecasting/SKILL.md` |
 | 1.21.8 | `meta/personal-ai-employees/SKILL.md` |
 | 3.5.2 | `meta/personal-ai-os/SKILL.md` |
-| 2.72.0 | `meta/ri-retrospective/SKILL.md` |
+| 2.73.0 | `meta/ri-retrospective/SKILL.md` |
 | 1.0.0 | `meta/shendeng-psychology/SKILL.md` |
 | 1.15.18 | `meta/skill-hardline-and-curator/SKILL.md` |
 | 1.0.0 | `meta/thinking-model-router/SKILL.md` |
diff --git a/engineering/ei-reliability/SKILL.md b/engineering/ei-reliability/SKILL.md
index d76145e..06007ec 100644
--- a/engineering/ei-reliability/SKILL.md
+++ b/engineering/ei-reliability/SKILL.md
@@ -3,7 +3,7 @@ name: ei-reliability
 description: 设计可失败长流程的可靠性机制：Saga 补偿、幂等键、断点续跑、有界重试+抖动、死信队列与错误预算燃烧率告警。适用：多步写操作、跨系统调用、崩溃续跑或防雪崩。不适用：任务开跑前 EDG 规划与 CCS 证书（转 execution-intelligence）或单次 bug 排障（转 wb-debug-loop）。
 module: EI
 modules: EI,VI
-version: 3.98.0
+version: 3.99.0
 ---
 # EI · 执行可靠性（Reliability Engineering）
 > 本技能是 Personal AI OS 13 模块中 **EI（执行智能）** 的可靠性载体（与 `engineering/execution-intelligence` 互补：后者管 EDG 依赖图 / Guard 风险门禁 / GDR 复用判定 / CCS 证书；本技能管"失败后怎么不丢状态、能续、能回"）。
@@ -434,21 +434,17 @@ version: 3.98.0
 ## §r1378C · 熔断器 Circuit Breaker（EI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1378C_熔断器.md`）（3 独点全文见上方 ref，内容零丢失；本行仅留路由）
 
 ## §r1381C · 蓝绿部署 Blue-Green Deployment（2026-12-16 实拉，≥2 一手，3 独点；全文见 `references/r1381C_蓝绿部署.md`）
-
 ## §r1384C · 流量镜像 / 影子流量：零用户风险预验证（EI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1384C_流量镜像.md`）（本行仅留路由，内容零丢失）
 ## §r1397B-1 · 批量派发的四个天花板与重跑半径（2026-12-17 实拉，Activepieces 一手；全文见 `references/r1397B-1_批量派发.md`）（本行仅留路由，内容零丢失）
 ## §r1401A-3 · 模型日间波动：方差下限、污染第一因、事故窗口恢复（2026-12-17 实拉，Anthropic 复盘 + Scale AI 一手，3 独点；全文见 `references/r1401A-3_模型日间波动.md`）（本行仅留路由，内容零丢失）
 ## §r1413B · 负载卸载 Load Shedding（EI · 2026-12-18 实拉，≥5 独立域一手，4 独点；全文见 `references/r1413B_负载卸载.md`）（本行仅留路由，内容零丢失）
 ## §r1457C · 公平队列调度：WFQ/GPS 虚拟完成时刻 vs DRR 赤字轮询（EI · 2026-12-19 实拉，≥6 独立域一手，4 独点；全文见 `references/r1457C_公平队列调度WFQ与DRR.md`）
-
 ## r1489C · 死信队列 DLQ：毒消息隔离、诊断与重放（EI · 2026-12-20 实拉，AWS SQS/Azure+Redisson+Vetora+AWSLabs+MichaelSam ≥5 独立域一手；全文 `references/r1489C_死信队列DLQ.md`）（本行仅留路由，内容零丢失）
 ## r1505A-2 · 状态库升级四不：不降级、不自作主张重放、迁移单一所有者带回执、恢复不在原地（来源：docs.openclaw.ai `/start/why-openclaw/versioned-state-guarded-upgrades`（2,534 字符，2026-12-21 r1505A 实拉）；逐串命中 `Schema carry a two-place version contract; a build refuses to open a database newer than itself`（原文 `Schemas carry a two-place version contract; a build refuses to open a database newer than itself`） / `openclaw update refuses targets whose declared schema support is older than your on-disk databases` / `openclaw doctor --fix is the single owner of file-to-SQLite migrations and records a receipt for each one` / `Whole-archive verification does not bind ordinary file payloads to content hashes; restore never happens in place` / `Restart recovery sends one ordinary resume input per running root session after graceful shutdown; crashes deliberately resume nothing, and a crash-loop breaker keeps the control plane reachable while suppressing channel autostart` / `missing or inconsistent registry data is an error, never a fallback to latest`）（全文见 references/knowledge-base.md §r1505A-2，本行仅留路由）
-
 ## r1571C-2 · 密钥状态要枚举成"故障态 → 动作"，且本地能力不该被远程故障拖死（全文见 `references/knowledge-base.md` §r1571C-2，本行仅留路径）
 ## r1572C-3 · 定时任务的三态历史与"只回捞真错过"（来源：docs.openclaw.ai `releases/2026.8.1/automations-and-scheduling`，4,525 词，2026-12-24 r1572C 一手实拉）→ 全文见 `references/knowledge-base.md` §r1572C-3。要点：运行历史分**跑了没/送达没/完成没**三态；catch-up **只回捞无终态**的（真错过的时间点、排队项、改期提醒、中断的一次性任务），有持久终态不重放、退役任务不复活；时区三规则（永不发生→跳过、重复→取第一次、显式 offset 重启后仍守）；循环/一次性/手动/补跑/退出任务/脚本**共用一个容量池**，强制运行不把循环任务拽离自然日程；连接工具权限＝创建时快照＋每次运行按当前策略复核。**提升层**：工作流（调度与补跑）／可复用 Skill（无终态才回捞）。触发词：三态历史、catch-up 准入、DST 三规则、容量共池、权限快照复核。
 ## r1573C-3 · 策略变更与在飞工作冲突要"明确拒绝"，不要挂住（全文见 `references/knowledge-base.md` §r1573C-3，本行仅留路径）
 ## §r1574C-4 · 停机"失败"多半是宽限算错：按剩余清理预算结算，进程身份按 PID+归属核对（来源：docs.openclaw.ai `releases/2026.11.8`，7,687 词，2026-12-24 r1574C 一手实拉；逐串命中 `letting shutdown settlement use the remaining process cleanup budget` / `subagents take longer than one second to stop` / `a sidecar takes longer than five seconds to stop but finishes cleanly during final shutdown` / `refusing to scrub live workers owned by another process` / `a stale PID is reused during scrubbing`；全文见 `references/knowledge-base.md` §r1574C-4，本行仅留路由）
-
 ## r1579A-2 · 在线备份报错先分"文件在变"与"库已坏"：抖动等安静再试，上限三次（全文见 `references/kb/019.md` §r1579A-2，本行仅留路由）
 - **r1589C-2** 一次性本地 agent 超时：保留已完成答案，但退出码必须非零并提示先查已完成（来源：openclaw releases 2026.12.19 §Security and Privacy+Other Bug Fixes；逐串命中 `Keeps the finished answer when a one-time local agent run times out waiting for commands.` / `The command line still reports the timeout and warns that results are missing.` / `Check what completed before rerunning commands.`）→ 全文见 `references/knowledge-base.md` §r1589C-2；本行仅留路由。
 - **r1590A-2** 网络切换后「就绪」的 socket 要主动探活：15 秒无消息即重连（来源：openclaw releases 2026.12.8 §Native Apps；逐串命中 `Fixes Android Gateway connections appearing ready while silently dropping traffic after a network change.` / `reconnects if no message arrives within the normal 15-second timeout.`）→ 全文见 `references/knowledge-base.md` §r1590A-2；本行仅留路由。
@@ -487,7 +483,6 @@ version: 3.98.0
 - 独点2：PostgreSQL commit 9ccdd7f（2018-11-19）改为首次 fsync 失败即 PANIC（WAL 同策略）；`data_sync_retry` 默认 off，失败抛 PANIC 并 crash，文档明确重试可能假成功、唯一免丢数据是从 WAL 恢复；on 仅限确认 OS 不丢 dirty data 或测试用途。
 - 独点3：判据＝fsync/fdatasync EIO 视为 fail-stop 而非瞬态错误；默认 off；故障后停止 checkpoint/写入→crash/restart→WAL 或副本恢复；核对内核/FS 语义、注入 EIO 演练、告警；反模式＝重试 fsync 当成功、降级 warning 继续 checkpoint、未确认 OS 语义就开 data_sync_retry；参照 GitHub lockedfs 的 fsyncgate latch。
 - 来源标注（2026-12-27）：https://wiki.postgresql.org/wiki/Fsync_Errors；https://www.postgresql.org/docs/current/runtime-config-error-handling.html；https://danluu.com/fsyncgate/；https://www.usenix.org/system/files/atc20-rebello.pdf；https://git.postgresql.org/gitweb/?p=postgresql.git;a=commit;h=9ccdd7f66e3324d2b6d3dec282cfa9ff084083f1；https://lwn.net/Articles/752063/ ｜ 判重双键 `fsyncgate`/`fsync 失败` 0 命中；提升层：工作流/可复用 Skill；触发词：fsyncgate、fsync 失败、fsync EIO、data_sync_retry、PANIC on fsync、write-back error、dirty page、checkpoint 失败、WAL recovery、durability。
-
 ## r1644A · Kingman/VUT 队列近似：等待≈变异×利用×服务时间，ρ→1 时等待爆炸（EI · 2026-12-27 实拉，6 站一手 + GitHub 同类；全文 `references/r1644A_KingmanVUT队列近似.md`）
 - 独点1：稳定 G/G/1 的 Kingman/VUT 近似 `E[Wq] ≈ ((Ca²+Ce²)/2)×(ρ/(1−ρ))×te`（V=变异、U=利用因子、T=有效过程时间）；M/M/1 时精确（ρ=0.8 得 Lq=3.2、系统内 L=4）；L=ρ/(1−ρ) 在 ρ=.90/.95/.99 时为 9/19/99，利用率越接近 1 等待双曲爆炸。
 - 独点2：边界＝稳定、单台或可聚合、ρ<1、有限矩、一致单位；约 ρ>0.65 重交通最准；`te` 必须含故障/换型/返工/中断；ρ≥1 分母失效、队列按 Bc=μ−λ 线性增长，ρ=1 后小故障无法自愈；多服务台/有限缓冲/优先级/阻塞/返工回路/共享资源需专门近似或仿真；零变异的确定性能力差也会积压。
@@ -498,3 +493,8 @@ version: 3.98.0
 - 独点2：OSDI 2004 原型 411–601 ms/EJB vs 7,699 ms 全应用 vs 19,083 ms JVM/JBoss；8 节点集群 162 失败请求 vs JVM 2,280；端到端失败请求 −65%、感知停机 −78%；无故障稳态吞吐损失 <1%（E2）；会话外置吞吐降 <2% 且延迟不可感知（E5）。
 - 独点3：判据＝先拆 MTTR 构成（组件→进程→整机 failover），每级设阈值/升级次数/总超时；微重启后核对数据一致性、外部资源回收、错误率/升级率/复发率；边界＝修不了下层故障、跨组件非原子共享状态、长流程；反模式＝全量重启当第一反应、对有状态组件不先外置就套、把恢复快当不丢数据。
 - 来源标注（2026-12-27）：https://www.usenix.org/event/osdi04/tech/full_papers/candea/candea.pdf；https://arxiv.org/html/cs/0406005v2；https://arxiv.org/html/cs/0403007v1；https://www2.eecs.berkeley.edu/Pubs/TechRpts/2002/Archive/CSD-02-1175.pdf；https://dslab.epfl.ch/pubs/tiers.pdf；https://pages.cs.wisc.edu/~remzi/Classes/838/Fall2001/Papers/hpts01.pdf ｜ 判重双键 `microreboot`/`recovery-oriented computing` 0 命中；提升层：工作流/可复用 Skill；触发词：microreboot、ROC、recovery-oriented computing、MTTR、microrejuvenation、component restart、recovery experiments、fail-fast。
+## r1648A · CrashMonkey 与 B³ 有界黑盒崩溃一致性测试：只崩在持久化点，按边界穷举负载（EI · 2026-12-27 实拉，6 站一手 + GitHub 同类；全文 `references/r1648A_CrashMonkey有界黑盒崩溃测试.md`）
+- 独点1：B³ 不改文件系统代码，按边界穷举 1–3 个核心操作负载，只在 fsync/fdatasync/sync 持久化点后崩；CrashMonkey 记录块 IO+checkpoint→COW 块设备做崩溃快照/oracle→AutoChecker 比对已持久化文件与元数据；ACE 自动生成负载并补依赖。
+- 独点2：5 年 26 个 Linux 崩溃 bug 中 24 个可用 ≤3 操作复现（xfstests 482 项仅 26 项=5% 崩溃一致性）；复现 24/26、跨 7 内核版本；新发现 10 个 bug（btrfs 8/F2FS 2，7 个自 2014，4 个补丁）+ FSCQ 1 个；3.37M 负载/2 天/65 机/2866 机分钟；4.6s 出报告。
+- 独点3：判据=列持久化点→逐点注入崩溃→oracle 对照文件内容与元数据→保留小型确定性回归；边界=sound but incomplete、不崩系统调用中途、不重排 IO、假设 journal/COW 核心正确、不测未显式持久化的迟到丢失、黑盒不定位代码行；反模式=拿 fsync 成功/xfstests 全绿/fsck 通过当崩溃一致性证明。
+- 来源标注（2026-12-27）：https://www.usenix.org/system/files/osdi18-mohan.pdf；https://www.usenix.org/conference/osdi18/presentation/mohan；https://utsaslab.github.io/crashmonkey/；https://raw.githubusercontent.com/utsaslab/crashmonkey/master/README.md；https://github.com/utsaslab/crashmonkey；https://www.usenix.org/sites/default/files/conference/protected-files/vault19_slides_mohan.pdf ｜ 判重双键 `CrashMonkey`/`bounded black-box crash testing` 0 命中；提升层：工具/工作流/可复用 Skill；触发词：CrashMonkey、B³、bounded black-box crash testing、crash consistency、崩溃一致性、fsync crash point、AutoChecker、ACE、rename atomicity、xfstests、FSCQ。
diff --git a/engineering/ei-reliability/references/knowledge-base.md b/engineering/ei-reliability/references/knowledge-base.md
index c75c0ae..57e5e8a 100644
--- a/engineering/ei-reliability/references/knowledge-base.md
+++ b/engineering/ei-reliability/references/knowledge-base.md
@@ -37,3 +37,5 @@
 ## r1644A · Kingman/VUT 队列近似：等待≈变异×利用×服务时间，ρ→1 时等待爆炸（正文见 `references/r1644A_KingmanVUT队列近似.md`；零丢失，保留路由不掉链）
 
 ## r1646A · Microreboot 与恢复导向计算 ROC（正文见 `references/r1646A_微重启与恢复导向计算ROC.md`；零丢失，保留路由不掉链）
+
+## r1648A · CrashMonkey 与 B³ 有界黑盒崩溃一致性测试（正文见 `references/r1648A_CrashMonkey有界黑盒崩溃测试.md`；零丢失，保留路由不掉链）
diff --git "a/engineering/ei-reliability/references/r1648A_CrashMonkey\346\234\211\347\225\214\351\273\221\347\233\222\345\264\251\346\272\203\346\265\213\350\257\225.md" "b/engineering/ei-reliability/references/r1648A_CrashMonkey\346\234\211\347\225\214\351\273\221\347\233\222\345\264\251\346\272\203\346\265\213\350\257\225.md"
new file mode 100644
index 0000000..b7ddd1e
--- /dev/null
+++ "b/engineering/ei-reliability/references/r1648A_CrashMonkey\346\234\211\347\225\214\351\273\221\347\233\222\345\264\251\346\272\203\346\265\213\350\257\225.md"
@@ -0,0 +1,54 @@
+# r1648A · CrashMonkey 与 B³ 有界黑盒崩溃一致性测试：只在持久化点崩，按边界穷举工作负载（EI · 2026-12-27 实拉）
+
+> 定位：bounded black-box crash testing（B³，有界黑盒崩溃一致性测试）不修改文件系统代码，在有限工作负载空间内穷举文件系统操作序列，**只在 fsync/fdatasync/sync 等持久化点后**模拟断电崩溃，再比较恢复后的文件/目录与干净参考状态（oracle）；CrashMonkey 做记录-重放-自动检查，ACE 做自动工作负载生成（E1；E4；E6）。
+> 相邻分工：§r1642A fsync 失败不可重试（fsyncgate）管运行时持久化失败语义；§r1646A Microreboot/ROC 管故障后如何快速恢复；§r1631C Crash-Only 管“崩溃即恢复”的设计假设。本条补**持久化点上的崩溃一致性验证与自动 oracle 测试**，不重写 fsync 错误语义。
+
+## 一、B³ 机制与工具链
+
+- **崩溃一致（crash consistent）定义（E1）**：崩溃/断电/内核 panic 后文件系统恢复到正确状态——内部数据结构一致，且崩溃前**已成功持久化**的文件与目录不丢失、不损坏；未显式持久化的数据不在 B³ 的正确性承诺内。
+- **B³ 的四个边界（E1，Table 3）**：① 核心操作数最多 **3**（seq-1/2/3）；② 2 个深度为 2 的目录、每目录 2 个唯一文件；③ 数据写入覆盖文件开头/中间/末尾与追加（粗粒度重叠区间）；④ 从 100MB 干净新文件系统镜像起步。ACE 还会补全参数与依赖（如先创建再 rename），并在每个操作后可选插入 fsync/fdatasync/sync。
+- **为什么可行（E1）**：作者研究 5 年内 26 个 Linux 崩溃一致性 bug，发现 24/26 可用 **≤3 个核心操作**复现，且全部与 fsync 类持久化点后的崩溃有关；xfstests 的 482 个 POSIX 正确性测试中仅 **26 个（5%）**是崩溃一致性测试。
+- **CrashMonkey 三阶段（E1；E4）**：① profile：内核 wrapper 块设备记录工作负载的块 IO 与 checkpoint（持久化点标记）；② 构造崩溃状态：内存 copy-on-write 块设备在持久化点做快照，生成崩溃镜像与对应 oracle（同一持久化点的干净参考镜像）；③ 自动检查：AutoChecker 比较 oracle 与恢复后镜像中的已持久化文件内容/元数据；无需为每个负载手写 checker，fsck 太慢且会漏数据丢失。
+- **ACE 与复现（E4；E5；E6）**：ACE 生成 J-lang 工作负载，适配成 CrashMonkey 的 C++ 测试或 xfstests 脚本；仓库预生成 **328 个 seq-1** 工作负载，单机约 **12 分钟**跑完 100MB btrfs。GitHub 同类：`utsaslab/crashmonkey`（211★，Apache-2.0）；后续 `sbu-fsl/CM-IOCov` 补输入/输出覆盖，`lluchs/suvi` 面向 PM 文件系统做 trace-replay。
+
+## 二、一手实验数据
+
+- **已知 bug 复现（E1）**：在 ext4、xfs、btrfs、F2FS 上跨 7 个内核版本复现 **24/26** 个已报告崩溃一致性 bug；说明 B³ 不需改文件系统代码，也不依赖形式化验证。
+- **新 bug（E1；E6；E4）**：发现 **10 个新 bug**——btrfs 8 个、F2FS 2 个，其中 7 个自 2014（内核 3.13）起就存在，4 个已提交补丁；后果含 rename 原子性破坏（文件消失或同时出现在两处）、fsync 文件/目录后条目丢失、已分配块丢失、恢复出错误文件大小、已持久化文件消失。另有 **1 个 FSCQ** 验证文件系统 bug（fdatasync 未正确持久化数据，出在未验证的 Haskell-C 绑定）。seq-1 单操作负载就发现 3 个新 bug；最典型的 btrfs rename 原子性 bug 还需对**无关兄弟文件**做 fsync 才触发。
+- **规模与耗时（E1，Table 4；E6）**：共测试 **3.37M** 个工作负载：seq-1 300、seq-2 254K、seq-3-data 120K、seq-3-metadata 1.5M、seq-3-nested 1.5M；在 65 台物理机上两天完成，合计 2,866 机器分钟；端到端产生 bug 报告平均 **4.6 秒**，构造崩溃状态与自动检查各约 **20ms**；平均内存 **20.12MB**，每个工作负载磁盘约 **480KB**。E6 另述 780 台 VM 并行时 seq-3 全量约需 15 天。
+
+## 三、边界、反模式与失效条件
+
+- **sound but incomplete（E1）**：不保证找到所有崩溃一致性 bug；有效性取决于边界选择与测试数量；不会暴露需要大量操作或耗尽文件系统资源的 bug（CrashMonkey 可跑，ACE 不会自动生成）。
+- **不测操作中途崩溃与 IO 重排（E1）**：只崩在持久化点，不模拟系统调用中途崩溃，也不重排 IO 请求；隐含假设 journaling/COW 等核心崩溃一致性机制本身正常，bug 在其余部分。
+- **不测“未显式持久化”的迟到丢失（E1）**：创建文件后等一小时再崩溃发现文件消失也属真 bug，但 B³ 不探索，因为耗时长且难确定性复现。
+- **黑盒不定位代码行（E1）**：可给确定性复现工作负载，根因仍需开发者进一步调查。
+- **反模式**：把“fsync 返回成功/测试全绿”当崩溃一致性已证；只跑 xfstests 常规测试（仅 5% 崩溃一致性覆盖）；用手写 checker 或 fsck 当 oracle；只测整机重启不测每个持久化点；把“没崩在语句中间”当已覆盖所有掉电状态；无边界地穷举导致不可行。
+
+## 四、可用判据（系统/Agent 持久化检查单）
+
+1. **列持久化点**：标出所有 fsync/fdatasync/sync、原子 rename、提交/回执、checkpoint、数据库 WAL/事务提交点；把“已在内存完成”与“已持久化”分开。
+2. **逐点崩溃重放**：在每个持久化点后分别注入崩溃，恢复后检查“已承诺持久化”的文件/目录/元数据仍在且内容正确（oracle 对照），并覆盖文件消失、重复出现、rename 原子性、块丢失等。
+3. **有界穷举而非随机点测**：对关键状态机限定操作数/对象集/数据类型，生成 1–3 步核心操作序列并补依赖；先跑 seq-1 再扩 seq-2/3，保留可复现工作负载进回归。
+4. **用自动 oracle**：为每个持久化点保存干净参考状态（内容 + 元数据）；不要用“服务能启动”或 fsck 通过替代；检查要同时看数据与元数据。
+5. **隔离与成本**：在 VM/容器/块设备快照上跑，不污染生产；估算工作负载数与运行时间，先保关键持久化路径的高价值边界；黑盒只负责发现与复现，根因另走调试。
+6. **Agent 落地**：对会话状态、任务断点、长期记忆写入、文件交付等做“崩溃点清单 + 小型确定性重放测试”；验收不可只看最终结果，要看每个持久化边界后的可恢复状态；接 §r1642A 处理 fsync 失败语义。
+
+## 五、来源（2026-12-27 实拉；本组选中 E1/E2/E3/E4/E5/E6/E8/E9 + GitHub 同类）
+
+- E1 Mohan, Martinez, Ponnapalli, Raju & Chidambaram (2018). *Finding Crash-Consistency Bugs with Bounded Black-Box Crash Testing.* OSDI 2018（PDF 963,586B，`2fce5f616140`）：https://www.usenix.org/system/files/osdi18-mohan.pdf
+- E2 USENIX OSDI'18 presentation page（37,959B，`d77f4bfadd2c`）：https://www.usenix.org/conference/osdi18/presentation/mohan
+- E3 CrashMonkey 项目页（22,077B，`1722cc11e003`）：https://utsaslab.github.io/crashmonkey/
+- E4 `utsaslab/crashmonkey` README（12,489B，`5d8faf77cc63`）：https://raw.githubusercontent.com/utsaslab/crashmonkey/master/README.md
+- E5 `utsaslab/crashmonkey` 仓库页（307,945B，`4907930b09a5`）：https://github.com/utsaslab/crashmonkey
+- E6 Mohan, *CrashMonkey and ACE* USENIX Vault'19 slides（2,489,308B，`fbf5998793ea`）：https://www.usenix.org/sites/default/files/conference/protected-files/vault19_slides_mohan.pdf
+- E8 OpenAlex TOCS 元数据（17,376B，`61eb8147aaf3`）：https://api.openalex.org/works/https://doi.org/10.1145/3320275 ；E9 Crossref（31,361B，`6896b05cbea5`）：https://api.crossref.org/works/10.1145/3320275
+- GitHub 同类 README：`sbu-fsl/CM-IOCov`（3,508B，`5f8a7d862713`）https://raw.githubusercontent.com/sbu-fsl/CM-IOCov/master/README.md ；`lluchs/suvi`（1,308B，`d016ecc3268b`）https://raw.githubusercontent.com/lluchs/suvi/main/README.md
+- GitHub Search：`CrashMonkey` 11 仓（200，55,782B，`879b4dfce00d`）；`crash consistency file system testing` 7 仓（200，173,563B，`9b1a763330c6`）；`bounded black-box crash testing` 0 仓（200，55B，`119407a3b745`）。
+- 失败/弃用：E7 ACM DL PDF 403（5,261B，`6748e2e795a4`）；E10 UT 镜像 503（98B，`9d435e55b549`）；GitHub repo API 403（rate limit）。未硬重试，核心事实由 E1/E6 与仓库 README 交叉核对。
+
+## 六、判重与落地
+
+- 写前全库（8,003 个文本文件；另扫近 3 日豆包 73/29/17 份、WB 0/10/0 份留痕）双键 `CrashMonkey`＝0、`bounded black-box crash testing`＝0；旁查 `crash consistency` 0、`FSCQ` 0；相邻旧条为 §r1642A fsyncgate 与 §r1646A Microreboot，仅作分工，不混算。
+- **提升层**：工具（持久化点 crash-replay + 自动 oracle 测试）／工作流（持久化契约与崩溃回归）／可复用 Skill（有界崩溃一致性检查单）。
+- **触发词**：CrashMonkey、B³、bounded black-box crash testing、crash consistency、crash-consistency testing、崩溃一致性、fsync crash point、AutoChecker、ACE、rename atomicity、persisted file disappears、xfstests、FSCQ、power-loss testing、crash replay。
\ No newline at end of file
diff --git "a/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1648_\344\270\211\350\275\256\345\256\236\346\213\211_EI_RI_MI_CrashMonkey\344\270\216\351\237\247\346\200\247\350\257\204\344\274\260\347\275\221\346\240\274\344\270\216\345\261\236\346\200\247\345\244\261\345\277\206.md" "b/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1648_\344\270\211\350\275\256\345\256\236\346\213\211_EI_RI_MI_CrashMonkey\344\270\216\351\237\247\346\200\247\350\257\204\344\274\260\347\275\221\346\240\274\344\270\216\345\261\236\346\200\247\345\244\261\345\277\206.md"
new file mode 100644
index 0000000..fc13dd9
--- /dev/null
+++ "b/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1648_\344\270\211\350\275\256\345\256\236\346\213\211_EI_RI_MI_CrashMonkey\344\270\216\351\237\247\346\200\247\350\257\204\344\274\260\347\275\221\346\240\274\344\270\216\345\261\236\346\200\247\345\244\261\345\277\206.md"
@@ -0,0 +1,158 @@
+# 豆包学习轮 r1648 留痕（2026-12-27）· EI / RI / MI · 三轮实拉
+
+- 轮号：**r1648**（上一轮 r1647；本轮 = r1647+1，续跑豆包自动学习 r 系列）
+- 日期目录：`memory/co-learn/doubao/2026-12-27/`
+- 触发：TaskID `19235033904642`（定时任务；用户原话「现在试试 然后把自动学习任务启动」——换号继承后恢复豆包侧自动学习）
+- 仓库/HEAD：`/home/user/Doubao/chats/auto-learn/AI-Skills`，写前 `3270e9c`（`main`，r1647；本地领先 `origin/main` 17 个提交：r1642–r1647）
+- 模块轮转：固定顺序 `TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI`（KI 论文域排除）；上一轮 r1647 为 TI/DI/VI，本轮取下一组 **EI / RI / MI**（r1646 已学 EI microreboot/ROC、RI AAR 四问、MI drawing effect，本轮换新主题）
+- 预读：`00_做前预读_共学三方纪律.md`（本体）、`memory/co-learn/doubao/00_做前预读_指针.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_换号继承_先读我.md`、`memory/co-learn/doubao/2026-12-26/2026-12-26_豆包换号上下文继承包.md`、r1647 留痕
+- 证据目录：`/home/user/Doubao/chats/auto-learn/r1648_sources/`（脚本、原始响应、提取文本、TSV 与判重基线；未入仓）
+
+## 一、判重基线（写前）
+
+- 扫描时点：`2026-12-27T16:41:17+08:00`；写前 HEAD `3270e9c`。
+- 全库文本文件：**8,003** 个（`git ls-files` 后取 9 种扩展名且首 4KB 无 NUL）。
+- 近 3 日留痕扫描：豆包 **73 / 29 / 17** 份，workbuddy **0 / 10 / 0** 份。
+- 写前双键全库 `git grep -I -i -w -l -F` 结果：
+
+| 模块 | 独点双键 A | 命中 | 独点双键 B | 命中 |
+|---|---|---:|---|---:|
+| EI | `CrashMonkey` | 0 | `bounded black-box crash testing` | 0 |
+| RI | `Resilience Assessment Grid` | 0 | `韧性评估网格` | 0 |
+| MI | `attribute amnesia` | 0 | `属性失忆` | 0 |
+
+- 邻近/旁查边界：`四潜力` 4 处（§r897B 与 RI 模块记忆只讲 Hollnagel 四潜力概念，无 RAG 工具结构/39 focus/64 题/六档/不可汇总）；`Resilience Analysis Grid` 0；`source monitoring` 9 处（§r775A 来源监控/错误记忆，和属性失忆不同层）；`source amnesia` 0；`crash consistency` 0、`FSCQ` 0。
+
+## 二、信源实拉表（逐站 URL / HTTP / 字节 / SHA1 前 12）
+
+### 2.1 网页/PDF/API 实拉（47 次尝试；200×37、403×6、503×3、000×1；200 中弃用 3，可用 34、核心采用 33 条含 1 镜像 + R5 备用）
+
+| ID | URL | HTTP | Bytes | SHA1 前12 | 判定/用途 |
+|---|---|---:|---:|---|---|
+| T_EI | https://www.usenix.org/system/files/osdi18-mohan.pdf | 200 | 963586 | `2fce5f616140` | 可用，已采用 |
+| E2 | https://www.usenix.org/conference/osdi18/presentation/mohan | 200 | 37959 | `d77f4bfadd2c` | 可用，已采用 |
+| E3 | https://utsaslab.github.io/crashmonkey/ | 200 | 22077 | `1722cc11e003` | 可用，已采用 |
+| E4 | https://raw.githubusercontent.com/utsaslab/crashmonkey/master/README.md | 200 | 12489 | `5d8faf77cc63` | 可用，已采用 |
+| E5 | https://github.com/utsaslab/crashmonkey | 200 | 307945 | `4907930b09a5` | 可用，已采用 |
+| E6 | https://www.usenix.org/sites/default/files/conference/protected-files/vault19_slides_mohan.pdf | 200 | 2489308 | `fbf5998793ea` | 可用，已采用 |
+| E7 | https://dl.acm.org/doi/pdf/10.1145/3320275 | 403 | 5261 | `6748e2e795a4` | 失败 403，未硬重试 |
+| E8 | https://api.openalex.org/works/https://doi.org/10.1145/3320275 | 200 | 17376 | `61eb8147aaf3` | 可用，已采用 |
+| E9 | https://api.crossref.org/works/10.1145/3320275 | 200 | 31361 | `6896b05cbea5` | 可用，已采用 |
+| E10 | https://www.cs.utexas.edu/~vijay/papers/osdi18-crashmonkey.pdf | 503 | 98 | `9d435e55b549` | 失败 503，未硬重试 |
+| R1 | https://erikhollnagel.com/ideas/resilience%20assessment%20grid.html | 200 | 400174 | `6ef409340aa3` | **弃用**：域名已变博彩垃圾页（BADAK178） |
+| R2 | https://www.arpansa.gov.au/sites/default/files/documents/2026-11/ARPANSA-SUP-2567%20THOF%20Resilience%20Assessment%20Grid.pdf | 000 | 0 | `-` | 超时 000，弃用 |
+| R3 | https://www.mdpi.com/2313-576X/6/4/51/htm | 200 | 492207 | `c66240142ea4` | 可用，已采用 |
+| R4 | https://www.mdpi.com/2313-576X/6/4/51/pdf | 200 | 1843286 | `3242b523ece9` | 可用，已采用 |
+| R5 | https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0239472 | 200 | 194410 | `95a4c480b823` | 可用（与 R6 同文备用，未单引） |
+| R6 | https://pmc.ncbi.nlm.nih.gov/articles/PMC7505428/ | 200 | 203950 | `429c0cc1890d` | 可用，已采用 |
+| R7 | https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0277289 | 200 | 194013 | `dc5883d04362` | 可用，已采用 |
+| R8 | https://pmc.ncbi.nlm.nih.gov/articles/PMC9635744/ | 200 | 268066 | `305422d04f1e` | 可用，已采用 |
+| R9 | https://resilienceroundup.com/issues/measuring-system-resilience-with-the-resilience-analysis-grid/ | 200 | 26223 | `87263e41f76d` | 可用，已采用 |
+| R10 | https://onlinelibrary.wiley.com/doi/full/10.1111/wej.12539 | 403 | 5287 | `5fd23c51abc2` | 失败 403，未硬重试 |
+| R11 | https://api.openalex.org/works/https://doi.org/10.1371/journal.pone.0277289 | 200 | 27181 | `77e3527ad403` | 可用，已采用 |
+| R12 | https://api.crossref.org/works/10.1371/journal.pone.0277289 | 200 | 16635 | `d7f584ce426a` | 可用，已采用 |
+| M1 | https://journals.sagepub.com/doi/full/10.1177/0956797617742158 | 503 | 91 | `24b9a495b95c` | 失败 503，未硬重试 |
+| M2 | https://api.openalex.org/works/https://doi.org/10.1177/0956797617742158 | 200 | 22382 | `c550c5a45a8b` | 可用，已采用 |
+| M3 | https://api.crossref.org/works/10.1177/0956797617742158 | 200 | 7283 | `5d341ed2423f` | 可用，已采用 |
+| M4 | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1177/0956797617742158?fields=title,abstract,year,authors,venue,externalIds,openAccessPdf | 200 | 1917 | `f2a3eff96a00` | 可用，已采用 |
+| M5 | https://psychologicalsciences.unimelb.edu.au/__data/assets/pdf_file/0005/3103367/2017ChenHowe.pdf | 403 | 5443 | `5d872d6bf4ab` | 失败 403，未硬重试 |
+| M6 | https://www.unige.ch/fapse/PSY/persons/kerzel/reprints/born.puntiroli.jordan.kerzel.2019.pdf | 200 | 6171 | `ade3fa67d430` | **弃用**：返回 HTML 非 PDF |
+| M7 | https://jov.arvojournals.org/article.aspx?articleid=2651746 | 403 | 919 | `a9c0d6793848` | 失败 403，未硬重试 |
+| M8 | https://memlab.yale.edu/sites/default/files/files/1993_Johnson_Hashtroudi_Lindsay_PsychBull.pdf | 200 | 4911725 | `ce54917740b7` | **弃用**：扫描 PDF 仅 26 chars |
+| M9 | https://api.openalex.org/works?search=attribute%20amnesia&per-page=10 | 200 | 197243 | `41285986da56` | 可用，已采用 |
+| M10 | https://api.crossref.org/works?query.title=Amnesia%20for%20Object%20Attributes&rows=5 | 200 | 16478 | `f8328a951755` | 可用，已采用 |
+| M11 | https://api.openalex.org/works?search=Is%20Source%20Information%20Automatically%20Available%20in%20Working%20Memory&per-page=5 | 200 | 112669 | `26a7b5e171cf` | 可用，已采用 |
+| X1 | https://raw.githubusercontent.com/ResilienceEngineers/RAG/main/index.html | 200 | 41500 | `1362843ee8ef` | 可用，已采用 |
+| X2 | https://resilienceengineers.github.io/RAG/ | 200 | 41500 | `1362843ee8ef` | 可用（X1 镜像同 SHA1） |
+| X3 | https://api.openalex.org/works/https://doi.org/10.1037/xhp0000133 | 200 | 17299 | `9a0593ff0a9b` | 可用，已采用 |
+| X4 | https://api.crossref.org/works/10.1037/xhp0000133 | 200 | 2379 | `4b1892853726` | 可用，已采用 |
+| X5 | https://api.openalex.org/works/https://doi.org/10.1177/0956797614560648 | 200 | 15188 | `b54845ad7529` | 可用，已采用 |
+| X6 | https://api.crossref.org/works/10.1177/0956797614560648 | 200 | 8998 | `8fedd91b4357` | 可用，已采用 |
+| X7 | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1037/xhp0000133?fields=title,abstract,year,authors,venue,externalIds,openAccessPdf | 200 | 1013 | `9120bead5cbe` | 可用，已采用 |
+| X8 | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1177/0956797614560648?fields=title,abstract,year,authors,venue,externalIds,openAccessPdf | 200 | 886 | `0a6552140528` | 可用，已采用 |
+| X9 | https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=29442592&retmode=xml | 200 | 5278 | `0209530ccf93` | 可用，已采用 |
+| X10 | https://peerj.com/articles/4016/ | 403 | 5175 | `53051008976b` | 失败 403，未硬重试 |
+| X11 | https://pdfs.semanticscholar.org/87b7/479868689239febab0451886943562194434.pdf | 200 | 450497 | `87b747986868` | 可用，已采用 |
+| X12 | https://www.nature.com/articles/s41598-023-41642-z.pdf | 503 | 8739 | `6abed1a48ae1` | 失败 503，未硬重试 |
+| X13 | https://www.psychologytoday.com/ie/blog/illusions-delusions-and-reality/202006/instant-amnesia | 403 | 548 | `0004d4f82b54` | 失败 403，未硬重试 |
+| X14 | https://osf.io/z83xd/download | 200 | 289024 | `0fb15dabaabb` | 可用，已采用 |
+
+- 小结：`200×37` 中 R1 域名被占成博彩垃圾页、M6 非 PDF、M8 扫描 PDF 仅 26 chars，均**弃用不采信**；R5 与 R6 同文备用、X2 为 X1 镜像（同 SHA1），其余 200 均可用。所有失败源未硬重试。
+
+### 2.2 GitHub Search（所有学习的根本；9/9 HTTP 200）
+
+| ID | Query | HTTP | Bytes | SHA1 前12 | 总仓数 | Top 结果（节选） |
+|---|---|---:|---:|---|---:|---|
+| G1 | `CrashMonkey` | 200 | 55782 | `879b4dfce00d` | 11 | vigossjjj/CrashMonkey4IOS ★343 MIT / iOS Monkey Test Tool. ; utsaslab/crashmonkey ★211 Apache-2.0 / CrashMonkey: tools for testing file-system reliability (OSDI 18) ; mokemokechicken/CrashMonkey ★200 MIT / Monkey Test Tool For iOS ; DoctorQ |
+| G2 | `crash consistency file system testing` | 200 | 173563 | `9b1a763330c6` | 7 | klonnet23/helloy-word ★97 None /     {   "releases": {     "2.0.4": [       "[Fixed] Refresh for Enterprise repositories di ; sbu-fsl/CM-IOCov ★2 Apache-2.0 / CM-IOCov: Enhancing Input Coverage in CrashMonkey for File System Crash-Consisten |
+| G3 | `bounded black-box crash testing` | 200 | 55 | `119407a3b745` | 0 |  |
+| G4 | `resilience assessment grid` | 200 | 33550 | `02c7d113f743` | 5 | BhavyaVerma123/SmartGridResilience_Cloud_Project_2026 ★0 NOASSERTION / Cloud resilience assessment framework for smart powergrid systems using multi agent artifi ; ResilienceEngineers/RAG ★0 None / Resilience Assessment Grid - Hollnagel ; S |
+| G5 | `resilience analysis grid` | 200 | 58985 | `eed49759a9e3` | 29 | Ali-Marandi/grid-resilience ★108 MIT / Graph-based N-1 resilience analysis for small power networks. ; Roberock/Heat_and_Electric_powerNetwork ★18 None / Heat and electric grid simulation and resilience analysis ; emliang/Heat-Analysis ★5 C |
+| G6 | `resilience engineering questionnaire` | 200 | 55 | `119407a3b745` | 0 |  |
+| G7 | `attribute amnesia` | 200 | 11536 | `dac6b4410cd3` | 2 | Lixeeone/Asymmetric-Attribute-Amnesia-Simulation ★0 MIT / In silico lesion study on asymmetric attribute amnesia: Simulating feature binding dynamic ; PALM-Lab/AA_demo ★0 None / Demo of the attribute amnesia effect, based on Chen and Wyble  |
+| G8 | `attribute amnesia psychology` | 200 | 55 | `119407a3b745` | 0 |  |
+| G9 | `working memory surprise test` | 200 | 163724 | `c17a1745eee7` | 2 | klonnet23/helloy-word ★97 None /     {   "releases": {     "2.0.4": [       "[Fixed] Refresh for Enterprise repositories di ; VinayakVasisht/the-prodigal-son-inspiration- ★9 None / On Friday, August 23, 1912, four-year-old Bobby Dunbar alon |
+
+### 2.3 GitHub 同类仓库抓取（29 次尝试：200×15、403×10、404×4；唯一内容=6 个仓库页 + 5 个 README + 2 个 readme-meta）
+
+| 组 | 类型 | URL | HTTP | Bytes | SHA1 前12 |
+|---|---|---|---:|---:|---|
+| GH3 | readme | https://raw.githubusercontent.com/lluchs/suvi/main/README.md | 200 | 1308 | `d016ecc3268b` |
+| GH5 | readme | https://raw.githubusercontent.com/PALM-Lab/AA_demo/main/README.md | 200 | 119 | `c63ae710451f` |
+| GH1 | page | https://github.com/utsaslab/crashmonkey | 200 | 307946 | `9d5d8388dd4b` |
+| GH1 | raw-master | https://raw.githubusercontent.com/utsaslab/crashmonkey/master/README.md | 200 | 12489 | `5d8faf77cc63` |
+| GH2 | page | https://github.com/sbu-fsl/CM-IOCov | 200 | 259628 | `1f54db23f33e` |
+| GH2 | raw-master | https://raw.githubusercontent.com/sbu-fsl/CM-IOCov/master/README.md | 200 | 3508 | `5f8a7d862713` |
+| GH3 | page | https://github.com/lluchs/suvi | 200 | 247174 | `af24368ff6b6` |
+| GH3 | raw-main | https://raw.githubusercontent.com/lluchs/suvi/main/README.md | 200 | 1308 | `d016ecc3268b` |
+| GH4 | page | https://github.com/ResilienceEngineers/RAG | 200 | 175810 | `cac3f37930f7` |
+| GH5 | page | https://github.com/PALM-Lab/AA_demo | 200 | 190035 | `c3e1d871f675` |
+| GH5 | raw-main | https://raw.githubusercontent.com/PALM-Lab/AA_demo/main/README.md | 200 | 119 | `c63ae710451f` |
+| GH6 | page | https://github.com/Lixeeone/Asymmetric-Attribute-Amnesia-Simulation | 200 | 206548 | `aab2e307a80a` |
+| GH6 | raw-main | https://raw.githubusercontent.com/Lixeeone/Asymmetric-Attribute-Amnesia-Simulation/main/README.md | 200 | 659 | `c00e238759a8` |
+
+- 唯一仓库 6 个：`utsaslab/crashmonkey`（★211 Apache-2.0，支持 ext2/3/4、xfs、F2FS、btrfs，已测内核 3.12–5.6，FSCQ/Yxv6）、`sbu-fsl/CM-IOCov`（★2 Apache-2.0，CrashMonkey 输入覆盖扩展，SYSTOR 2025，分支支持 Linux 5.6/6.12）、`lluchs/suvi`（★0，面向 PM 文件系统，Nix，trace/replay/atomicity 检查）、`ResilienceEngineers/RAG`（★0，单 `index.html`，四潜力各 5 focus=20 focus 简化演示）、`PALM-Lab/AA_demo`（★0，jsPsych 复现 Chen & Wyble 2016）、`Lixeeone/Asymmetric-Attribute-Amnesia-Simulation`（★0 MIT，in silico lesion / CLIP+DINO）。GitHub API repo 元数据 403（rate limit），未硬重试。
+
+## 三、深挖来源与证据
+
+### EI · CrashMonkey 与 B³ 有界黑盒崩溃一致性测试
+
+- **E1（Mohan et al., OSDI 2018）**：B³=不改文件系统代码、有界黑盒崩溃一致性测试；只在 fsync/fdatasync/sync 后崩，不测系统调用中途崩溃与 IO 重排；sound but incomplete。作者研究 26 个近 5 年 Linux 崩溃一致性 bug：24/26 可用 ≤3 个核心操作复现，全部来自 fsync 类调用后的崩溃；xfstests 482 个正确性测试中仅 26 个（5%）是崩溃一致性测试。
+- **E1 工具链与边界（Table 3）**：ACE 边界=最多 3 个核心操作、2 个目录深度 2、每目录 2 个唯一文件、写入覆盖文件 start/middle/end+append、从干净 100MB 镜像开始；CrashMonkey profile 记录块 IO+checkpoint（持久化点），COW 内存块设备构造崩溃快照与 oracle，AutoChecker 比较恢复后的已持久化文件/目录内容与元数据；无需手写 checker，fsck 慢且可能漏数据丢失。
+- **E1 结果**：复现 24/26 已知 bug（跨 7 个内核版本、3 个 FS）；发现 **10 个新 bug**（btrfs 8 + F2FS 2；7 个自 2014/kernel 3.13 已存在；4 个已提交补丁）+ 在 verified FSCQ 找到 1 个 fdatasync 绑定 bug；seq-1 也发现 3 个新 bug；典型 btrfs rename 原子性 bug 需对无关 sibling 文件 fsync 才触发；3.37M workloads（seq-1 300、seq-2 254K、seq-3-data 120K、seq-3-metadata 1.5M、seq-3-nested 1.5M）在 65 台物理机约 2 天、2,866 机分钟；端到端 4.6s 出报告、构造 crash state 20ms、检查 20ms；平均内存 20.12MB、每负载 480KB。
+- **E4/E5/E6**：README 确认 328 个预生成 seq-1 负载、单机 btrfs 100MB 约 12 分钟；Vault'19 slides 另述 780 VM 并行时 seq-3 全量约 15 天，并列出 rename 原子性、已持久化文件消失、目录项丢失、块丢失等后果。限制=需要 root/内核模块/VM；黑盒只给可复现工作负载，不定位代码行；假设 journaling/COW 核心机制正常；不测未显式持久化但等待后丢失的文件。
+
+### RI · Resilience Assessment Grid（RAG）韧性评估网格
+
+- **R3/R4（Klockner & Meredith 2020，Safety 6(4):51）**：RAG=Hollnagel Safety-II 四潜力（Respond / Monitor / Learn / Anticipate）的开放结构化问卷，旧名 Resilience Analysis Grid；通用版 **39 focus、64 题**；六档 Excellent/Satisfactory/Acceptable/Unacceptable/Deficient/Missing；五步开发法=形成性/诊断性问题→建组织功能模型映射四潜力→子集测试（无需全员）→每轮同一批人→纵向长期评估。试点：澳洲大型道路运输公司 3 个 depot、中层管理与主管、26 份发放 15 份回收（57.7%）、29 题（改编自 Hollnagel 书）、Yes/No/Unknown、雷达图。
+- **R7/R8（PLOS ONE 2022 / PMC9635744，医疗 RAG scoping review）**：多数研究用定性方法或文献综述；仅 **4 项**研究用定量问卷，其中 3 项还做访谈；题目数在四潜力间常失衡（例 23 vs 6 vs 5 vs 3）；没有明确方法规定如何定义与评分答案；题目求平均聚合被指有问题；RAG 不规定四潜力权重。
+- **R6（PMC7505428，ED-RAG）**：急诊适配版问卷约 2 小时/份；雷达图 foci/潜力顺序会影响面积，从而影响潜力分与系统分；无公认优秀/满意等阈值定义；RAG 不是系统能力的绝对评级，只是支持比较不同潜力轮廓的相对评估，且是特定条件下的快照，必须多次重复。
+- **R9（Resilience Roundup 评述）**：Hollnagel 警告不要聚合成单一数字（问题未加权、档位间距不等）；RAG 本身是一种持续 monitoring，需连续问、跨层级/多视角；问题照文档写会滑成“文档写得好不好”的代理；结果不会自动告诉你该做什么干预，建议先访谈开发问题，再与参与者讨论结果。GitHub 实现 `ResilienceEngineers/RAG` 仅 20 focus 简化演示（见 §2.3），不可当完整量表。
+
+### MI · Attribute Amnesia 属性失忆
+
+- **X11（Chen & Howe 2017, PeerJ 5:e4016，PDF 全文）**：四个实验；属性失忆在熟悉颜色（p<.001）与重复动物（p=.001）上出现，在独特/新颖动物上大幅减弱/可能消除（p=.02）；Table 1：Exp1 颜色意外题 48%（10/21）、控制 1 100%，位置 0.76；Exp2 重复动物 45%（10/22）、控制 1 91%，位置 0.86；作者结论“novel stimuli greatly reduced AA”。
+- **X14（Chen, Carlson & Wyble 2018, Psychological Science，OSF 预印本）**：实验 1 两组各 20 名 Penn State 本科生；先反复报告颜色词墨水颜色的一致性，意外题问墨水颜色；不一致组错误 **40%（8/20）** vs 一致组 **10%（2/20）**，χ²(1,N=40)=4.800，p=.028，φ=.35；8 名错报者中 6 名（75%）把来源归错；pre-surprise 错 2–3%，control 约 5% 或更低。结论：来源格式信息常未自发存入工作记忆，source amnesia 可起于编码缺失而非长时遗忘。
+- **M2/X3–X8/X9**：Chen & Wyble 2015（Psych Science 26:203–210，DOI 10.1177/0956797614560648）与 2016（JEP:HPP 42:225–234，DOI 10.1037/xhp0000133，PMID 26348066）元数据核对；2016 机制=attribute amnesia 反映注意信息的记忆巩固缺失；强制把关键属性保持几百毫秒（约 100ms）可大幅减弱/消除；位置信息对视觉属性较特殊、不易 AA。GitHub 同类见 §2.3。
+
+## 四、本轮独点（3 模块 × 各 1 条，双键均 0 命中）
+
+1. **EI · r1648A · CrashMonkey 与 B³ 有界黑盒崩溃一致性测试**：不改文件系统代码，在有限空间穷举 1–3 个核心操作负载，只在 fsync/fdatasync/sync 持久化点后崩；CrashMonkey 记录块 IO+checkpoint→COW 块设备做崩溃快照与 oracle→AutoChecker 比对已持久化文件/元数据，ACE 自动生成负载并补依赖。证据：5 年 26 个 Linux 崩溃 bug 中 24 个可用 ≤3 操作复现（xfstests 482 项仅 26=5% 崩溃一致性）；复现 24/26、跨 7 内核版本；新发现 10 个 bug（btrfs 8/F2FS 2，7 个自 2014，4 个补丁）+ FSCQ 1 个；3.37M 负载/2 天/65 机/2866 机分钟/4.6s 出报告。判据=列持久化点→逐点注入崩溃→oracle 对照文件内容与元数据→保留小型确定性回归；边界=sound but incomplete、不崩系统调用中途/不重排 IO、假设 journal/COW 核心正确、不测未显式持久化的迟到丢失、黑盒不定位代码行；反模式=拿 fsync 成功/xfstests 全绿/fsck 通过当崩溃一致性证明。提升层=工具+工作流+可复用 Skill；触发词=CrashMonkey、B³、bounded black-box crash testing、crash consistency、崩溃一致性、fsync crash point、AutoChecker、ACE、rename atomicity、xfstests、FSCQ。来源：E1/E2/E3/E4/E5/E6/E8/E9 + GH 同类。落地 `engineering/ei-reliability` v3.99.0（全文 `references/r1648A_CrashMonkey有界黑盒崩溃测试.md`）。
+2. **RI · r1648B · Resilience Assessment Grid（RAG）韧性评估网格**：Hollnagel Safety-II 四潜力问卷（Respond/Monitor/Learn/Anticipate）；通用版 39 focus/64 题；六档 Excellent/Satisfactory/Acceptable/Unacceptable/Deficient/Missing；五步开发法=形成性问题→功能映射→子集测试→同批人复测→纵向评估；试点 29 题/26 发 15 回（57.7%）。边界=医疗 scoping review 仅 4 项定量问卷（3 项加访谈）；题目数失衡例 23/6/5/3；无明确评分法、无权重、求平均聚合有问题；ED-RAG 五档约 2h/份；雷达顺序影响面积；无标准阈值；RAG 非绝对评级、仅相对轮廓快照需重复。判据=四潜力分开出题+访谈定题；同批子集纵向；报原始分布/缺失率；用雷达轮廓不压单一总分；若加权须先声明并做敏感性；结果带回参与者讨论转 2–3 行动；反模式=单次快照/压总分/换样本/照搬题目/文档代理/合规审计；与 §r897B 四潜力概念分工。提升层=工作流+可复用 Skill+工具；触发词=Resilience Assessment Grid、Resilience Analysis Grid、RAG、韧性评估网格、四潜力、respond/monitor/learn/anticipate、Safety-II、Hollnagel、radar profile。来源：R3/R4/R6/R7/R8/R9/R11/R12 + GitHub。落地 `meta/ri-retrospective` v2.73.0（全文 `references/r1648B_韧性评估网格ResilienceAssessmentGrid.md`）。
+3. **MI · r1648C · Attribute Amnesia 属性失忆**：刚注意并使用过的属性在意外测验中报告不出；是未巩固进工作记忆，不是没看见或事后遗忘；位置属性较特权（意外题 0.76 vs 颜色 0.48）；2016 实验强制保持关键属性几百毫秒可大幅减弱/消除。证据：PeerJ 2017 熟悉颜色 p<.001、重复动物 p=.001，独特动物 p=.02 大幅减弱；2018 来源信息实验每组 20 人，不一致组错误 40%（8/20）vs 一致组 10%（2/20），χ²=4.800 p=.028，错报者 75%（6/8）来源归错；来源格式常未自动存入工作记忆。判据=写时存 provenance（URL/文件/工具/会话/时间/引用片段或 hash）与内容分字段；来源缺失标 unverified；用意外来源测验审计；内容/来源/时间/会话等属性分开存；注意≠存储；边界=来源记录≠内容真实，与 §r775A 来源监控分工；反模式=从摘要反推来源/拿置信当来源完整。提升层=工作流+可复用 Skill+工具；触发词=attribute amnesia、属性失忆、source amnesia、source memory、来源信息、provenance、surprise test、working memory。来源：X11/X14/M2/M3/M4/M9–M11/X3–X9 + GitHub。落地 `meta/mi-memory` v1.21.0（全文 `references/r1648C_属性失忆AttributeAmnesia.md`）。
+
+## 五、收尾机检（commit 前）
+
+| 检查 | 命令 | 退出码 | 结果 |
+|---|---|---:|---|
+| 技能缺口审计 | `python3 _tools/skill_gap_audit.py` | 0 | 126 个 SKILL.md；硬缺口 0 / 软告警 0；frontmatter/name/description/本地引用/重复标题/KB 同步通过 |
+| 十三模块分类 | `python3 _tools/module_classify.py --check` | 0 | 十三模块主标签 126 个 / 全库 126 个 SKILL.md |
+| 技能索引 | `python3 _tools/verify_skill_index.py` | 0 | 三表实时同步、版本准确、8 类归档、description 非空、无旧路径；全部通过 |
+| 两层索引审计（staged） | `python3 _tools/two_layer_audit.py --staged` | 0 | 扫描 7162 个 md · 已拆自洽 3 个 · HARD 0 · WARN 0 |
+| 空白错误检查 | `git diff --cached --check` | 0 | 通过 |
+
+- 新条目版本：`engineering/ei-reliability` 3.98.0 → **3.99.0**；`meta/ri-retrospective` 2.72.0 → **2.73.0**；`meta/mi-memory` 1.20.0 → **1.21.0**。
+- SKILL.md 行数：EI **500**（加 5 行路由、删 5 空行，无旧正文丢失）；RI **500**（加 5 行路由、删 4 空行，无旧正文丢失）；MI **500**（加 5 行路由、删 4 空行，无旧正文丢失）。
+- 写前 6 个双键均 0 命中（见 §一）；写后仅本轮新增文件包含这些键，不构成旧库重复。
+- 精确暂存：仅 `git add` 本轮 16 个改动/新增文件（不 `git add -A`）；commit 使用 `user.name=doubao`、`user.email=doubao@local`，message `learn(r1648): CrashMonkey与RAG与属性失忆 3独点`。
+- 推送：`git push origin main` 按纪律只试 1 次；若失败即停、不重试、不强推，`r1648.patch` 与 `r1648_record.md` 待本机实例/WB 并入（执行结果以最终记录为准）。
diff --git a/meta/mi-memory/SKILL.md b/meta/mi-memory/SKILL.md
index ac7c553..378c595 100644
--- a/meta/mi-memory/SKILL.md
+++ b/meta/mi-memory/SKILL.md
@@ -1,7 +1,7 @@
 ---
 name: mi-memory
 description: 治理长期记忆（MEMORY.md 与模块记忆）的分层、容量、检索权衡、隐私不入、按来源级联删除与评测。适用：写入/整理/检索/清理长期记忆，处理记错了或记忆膨胀。不适用：跨代理日常收发交接（转 agent-guild）或技能去重（转 knowledge-governance）。
-version: 1.20.0
+version: 1.21.0
 module: MI
 modules: MI,AI
 ---
@@ -476,17 +476,13 @@ modules: MI,AI
 ## r1633C · 回忆高峰 Reminiscence Bump（正文见 `references/r1633C_回忆高峰ReminiscenceBump.md`；零丢失，保留路由不掉链）
 
 ## r1635C · 目的地记忆 Destination Memory（全文见 `references/r1635C_目的地记忆DestinationMemory.md`，本行仅留路由）
-
 ## r1637C · 情绪消退偏差 Fading Affect Bias（全文见 `references/r1637C_情绪消退偏差FadingAffectBias.md`，本行仅留路由）
-
 ## r1639C · 靶向记忆再激活 TMR（全文 `references/r1639C_靶向记忆再激活TMR.md`，本行仅留路由）
-
 ## r1642C · 动作记忆效应 Enactment Effect：执行动作优于阅读，但「做>看」取决于设计与测验（MI · 2026-12-27 实拉，5 站实拉；全文 `references/r1642C_动作记忆效应EnactmentEffect.md`）
 - 独点1：enactment effect=亲自执行动作短语（SPT）优于阅读（VT）/观察（EPT）/想象（IT）；Roberts 等 2022 元分析 145 行为研究/443 效应/7 神经影像/31 患者：总体 g=1.06（95%CI 0.93–1.18），经典 SPT vs VT g=1.23（1.09–1.36）；within g=1.27 vs between g=0.79，SPT vs EPT g=0.51、vs IT g=0.54，均显著低于 VT；Egger sandwich B=1.11/SE=.30/p<.001 提示发表偏倚。
 - 独点2：边界与自评盲区：SPT vs EPT 在再认常有效应，自由回忆看混列 vs 纯列，复杂动作序列未必优于观察；2025 动态连续动作视频报告 SPT 编码优于 EPT 但编码×再认方式有交互；Mulligan 2022 发现 SPT 的 JOL 分辨率显著低于 EPT/VT、与零无显著差异，逐项 JOL 还会削弱 enactment 效应（不能拿信心当记忆证据）。
 - 独点3：判据＝执行/观察/阅读/想象分账存（actor/action/object/context/outcome/time/source）；技能类保留执行轨迹、参数与结果并优先重放；按最终任务（再认/混合/简单短语 vs 纯列自由回忆/复杂序列）做小规模延迟测验；验收用延迟回忆/实际执行而非自评信心；未执行只标 proposed；反模式＝把 learning by doing 当无条件定律、把观察混进「我做过」。
 - 来源标注（2026-12-27）：https://bradyrtroberts.ca/uploads/Roberts%20et%20al.,%202022.pdf；https://pmc.ncbi.nlm.nih.gov/articles/PMC4681778/；https://www.danielhorschler.com/docs/MulliganEtAl-2022-Metamemory.pdf；https://uwaterloo.ca/news/arts-research/actions-speak-louder-words-when-it-comes-memory；https://pmc.ncbi.nlm.nih.gov/articles/PMC12350561/ ｜ 判重双键 `enactment effect`/`动作记忆效应` 0 命中；提升层：工作流/可复用 Skill；触发词：enactment effect、subject-performed task、SPT、EPT、VT、action memory、动作记忆效应、执行动作记忆、learning by doing、JOL。
-
 ## r1644C · meta-d′ 元认知效率：type-2 ROC 剥离任务表现，M-ratio=meta-d′/d′（MI · 2026-12-27 实拉，7 站一手 + GitHub 同类；全文 `references/r1644C_meta-d元认知效率M-ratio.md`）
 - 独点1：meta-d′＝与观察到的 type-2 ROC（信心区分自身对/错）最大似然拟合的“理想 type-1 SDT 观察者”的 d′；与 d′ 同尺度，理想时 meta-d′=d′；M-ratio=meta-d′/d′（1=理想，0.7≈70% 效率、约 30% 证据在生成信心时丢失）；d′ 很小时比值不稳，改用 M-diff=meta-d′−d′ 或 log 比值；原始 confidence–accuracy 相关/phi/gamma 受总体信心 bias 污染，一次自评拆不开 bias/sensitivity/efficiency。
 - 独点2：Maniscalco & Lau 2012 的 27 人空间 2IFC：平均 d′=1.78、meta-d′=1.37（t(26)=3.0, p=.006）、平均 M-ratio=.77、d′–meta-d′ r=.68；HMeta-d（MATLAB/JAGS，须 JAGS 3.4.0）已 deprecated；推荐 hmetad（R/brms/Stan，多层+试次级+response-specific+meta-Δ，M-ratio 默认 log link 保证非负）；Python 用 metadpy（MLE+PyMC NUTS）；注意模型可辨识性/收敛诊断警告。
@@ -497,3 +493,8 @@ modules: MI,AI
 - 独点2：M4 元分析 65 文献/110 效应量/7,921 人，总体 d=0.65；老年人>其他、简单词>复杂文本、有训练>最少指导、手指屏绘>笔/鼠标；反例 T7（n=91，术语+定义纯列，画/转述/书写三组无差异）；代价 T8：画图提高 hits 也提高 DRM 关键诱饵假报（vs 列特征假报更低）。
 - 独点3：判据＝离散词/短概念用 4–60s 自画草图（不评画技、不拿看现成图替代），复杂文本以转述/讲解为主；验收同时看延迟自由回忆与再认辨别（hits 与 false alarm 分报）；反模式＝宣布无条件 drawing effect、只测即时记忆、把人类效应直接套到 AI 权重。
 - 来源标注（2026-12-27）：https://api.openalex.org/works/https://doi.org/10.1080/17470218.2015.1094494；https://dcir.org/wp-content/uploads/2021/03/1-Fernandes-et-al-2018.pdf；https://devpsy.bnu.edu.cn/CN/10.16187/j.cnki.issn1001-4918.2024.01.04；https://api.openalex.org/works/https://doi.org/10.1177/1747021819869188 ｜ 判重双键 `drawing effect`/`绘图效应` 0 命中；提升层：工作流/可复用 Skill；触发词：drawing effect、drawing-to-learn、生成绘图、生成绘图效应、绘图效应、画图记忆、draw vs write、paraphrase、DRM、false alarm、Wammes。
+## r1648C · Attribute Amnesia 属性失忆：注意并使用过的属性不会自动进入工作记忆，来源信息须在当下显式记录（MI · 2026-12-27 实拉，8 站一手 + GitHub 同类；全文 `references/r1648C_属性失忆AttributeAmnesia.md`）
+- 独点1：attribute amnesia=刚注意并使用过的属性在意外测验中报告不出；是未巩固进工作记忆，不是没看见或事后遗忘；位置属性较特权（意外题 0.76 vs 颜色 0.48）；2016 实验强制保持关键属性几百毫秒可大幅减弱/消除。
+- 独点2：PeerJ 2017 熟悉颜色 p<.001、重复动物 p=.001，独特动物 p=.02 大幅减弱；2018 来源信息实验每组 20 人：不一致组错误 40%（8/20）vs 一致组 10%（2/20），χ²=4.800 p=.028，错报者 75%（6/8）来源归错；结论来源格式常未自动存入工作记忆。
+- 独点3：判据=写时存 provenance（URL/文件/工具/会话/时间/引用片段或 hash）与内容分字段；来源缺失标 unverified；用意外来源测验审计；内容/来源/时间/会话等属性分开存；注意≠存储；边界=来源记录≠内容真实，与 §r775A 来源监控分工；反模式=从摘要反推来源/拿置信当来源完整。
+- 来源标注（2026-12-27）：https://pdfs.semanticscholar.org/87b7/479868689239febab0451886943562194434.pdf；https://osf.io/z83xd/download；https://api.openalex.org/works/https://doi.org/10.1177/0956797617742158；https://api.semanticscholar.org/graph/v1/paper/DOI:10.1177/0956797617742158?fields=title,abstract,year,authors,venue,externalIds,openAccessPdf；https://api.openalex.org/works/https://doi.org/10.1037/xhp0000133；https://api.openalex.org/works/https://doi.org/10.1177/0956797614560648 ｜ 判重双键 `attribute amnesia`/`属性失忆` 0 命中；提升层：工作流/可复用 Skill/工具；触发词：attribute amnesia、属性失忆、source amnesia、source memory、来源信息、provenance、surprise test、working memory。
diff --git a/meta/mi-memory/references/knowledge-base.md b/meta/mi-memory/references/knowledge-base.md
index 8547dbf..cea6d27 100644
--- a/meta/mi-memory/references/knowledge-base.md
+++ b/meta/mi-memory/references/knowledge-base.md
@@ -34,3 +34,5 @@ SKILL.md 的 `## rNNN 下沉条目` 索引指向本文件的 `## §rNNN` 小节
 ## r1644C · meta-d′ 元认知效率：type-2 ROC 剥离任务表现，M-ratio=meta-d′/d′（正文见 `references/r1644C_meta-d元认知效率M-ratio.md`；零丢失，保留路由不掉链）
 
 ## r1646C · 生成绘图效应 Drawing Effect（正文见 `references/r1646C_生成绘图效应DrawingEffect.md`；零丢失，保留路由不掉链）
+
+## r1648C · Attribute Amnesia 属性失忆：注意并使用过的属性不会自动进入工作记忆（正文见 `references/r1648C_属性失忆AttributeAmnesia.md`；零丢失，保留路由不掉链）
diff --git "a/meta/mi-memory/references/r1648C_\345\261\236\346\200\247\345\244\261\345\277\206AttributeAmnesia.md" "b/meta/mi-memory/references/r1648C_\345\261\236\346\200\247\345\244\261\345\277\206AttributeAmnesia.md"
new file mode 100644
index 0000000..00491b8
--- /dev/null
+++ "b/meta/mi-memory/references/r1648C_\345\261\236\346\200\247\345\244\261\345\277\206AttributeAmnesia.md"
@@ -0,0 +1,47 @@
+# r1648C · Attribute Amnesia 属性失忆：注意并使用过的属性不会自动进入工作记忆，来源信息须在当下显式记录（MI · 2026-12-27 实拉）
+
+> 定位：attribute amnesia（属性失忆/属性遗忘）指人刚刚注意并使用过某物体的一个属性完成任务，却在意外测验中无法报告该属性；不是没看见，也不是记住后遗忘，而是该属性没有被巩固进工作记忆/未被编码（X11；X14；M2）。
+> 相邻分工：§r775A 错误记忆与来源监控管长时记忆中的来源归因错误/虚构；§r1642C 动作记忆效应管“执行 vs 观察”；§r1644C meta-d′ 管元认知效率；本条补**工作记忆层“注意/使用 ≠ 自动存储”及来源信息的编码失败**。
+
+## 一、现象与机制
+
+- **经典范式（X11；X14）**：预先多轮只要求报告目标的一个属性（如字母/数字阵列中字母的颜色），在第 N 个意外 trial（surprise trial）突然要求报告另一个刚用过的属性（如那个字母是什么）；被试前一轮还能准确报告颜色，意外题却答不出字母。随后控制 trial 一旦预期要报告该属性，成绩立刻回升。
+- **不是知觉失败而是巩固失败（M2；X14）**：Chen & Wyble 2015/2016 用“注意但未预期报告”的范式提出 attribute amnesia，归因于该属性未被巩固进工作记忆（缺乏记忆巩固/编码），而非视觉模糊或事后遗忘；2016 JEP:HPP 实验中，若强制被试把关键属性在记忆中保持几百毫秒（如 100ms）再用于选目标，属性失忆大幅减弱或消失。
+- **位置是特权属性（X11）**：视觉位置在意外测验中保持很高准确率（Exp1 位置 0.76 vs 颜色 0.48；Exp2 位置 0.86 vs 重复动物身份 0.45），说明并非所有被注意的属性都同样不被存储；颜色/身份等非位置属性更易出现属性失忆。
+- **来源信息也未必自动存储（X14；M4）**：Chen, Carlson & Wyble 2018 *Psychological Science* 把范式推进到“来源格式”，要求被试判断颜色词与墨水颜色是否一致，意外题问刚才的颜色来自“词义”还是“墨水”。实验 1 两组各 20 人：不一致组意外题墨水颜色错误率 **40%（8/20）**，一致组 **10%（2/20）**，χ²(1,N=40)=4.800，p=.028，φ=.35；8 名错报者中 6 名（75%）把来源归错。前测错误率约 2–3%，意外题后的控制 trial 错误率降到 5% 或更低。结论：来源格式信息常未自发存入工作记忆——所谓 source amnesia 可以起于编码缺失而非长时遗忘。
+
+## 二、证据与边界
+
+- **熟悉度/新颖性调节（X11，PeerJ 2017）**：四项实验比较熟悉与不熟悉刺激；属性失忆在颜色（p<.001）和重复动物图片（p=.001）上出现，在独特/新颖动物图片上大幅减弱、可能消除（p=.02）；作者结论“新颖刺激大幅减少属性失忆”。但后续研究显示有意义物体并非完全免疫，可能靠长时记忆/熟悉度“绕开”而非真正自动保留（R6）。
+- **经典实验量级（X11 Table 1）**：实验 1 颜色意外题正确率 **48%（10/21）**，控制 1 升到 **100%**（χ²(1,N=42)=14.9，p<.001）；实验 2 重复动物身份意外题 **45%（10/22）**，控制 1 为 **91%**（χ²(1,N=44)=10.5，p=.001）；位置在对应意外题分别 0.76、0.86，显著高于非位置属性。
+- **2018 来源实验边界（X14）**：实验 1 只测一组不一致/一致颜色词；样本为 Penn State 本科生（每组预设 20 人），结论是“来源信息不是自动可用”，不是“永远记不住来源”；当任务要求预期报告来源时表现会改变。
+- **机制解释边界**：属性失忆说明“注意力捕捉/在线使用”与“可报告的工作记忆痕迹”可分离；不能据此说长时记忆/语义知识不重要，也不能把人类工作记忆效应无条件外推到 LLM 权重；对 AI 的启示是**来源/语境/元数据在写入当下若未显式记录，事后未必可还原**。
+- **反模式**：把“模型刚用过/刚输出过”当“已可靠记住”；从摘要反推来源 URL/工具/时间；只存内容不存 provenance；把高置信回答当来源信息也完整；用一次追问问出“你从哪知道的”就当作审计证据。
+
+## 三、可用判据（记忆/证据链检查单）
+
+1. **写时记来源**：任何要长期使用的事实/决策/记忆条目，在写入当下存结构化 provenance：来源 URL/文件/工具调用/会话/时间/引用片段（或 excerpt hash）；内容与来源分字段保存，禁止事后由摘要重建。
+2. **来源缺失显式标记**：没有可靠来源的条目标 `unverified / source_missing`，检索时可召回内容但不得在对外结论中冒充有据；高影响动作前要求回溯到原始工具结果/文件。
+3. **用意外来源测验验收**：设计“刚做完任务后意外问来源”的小测（来自哪个工具/文件/轮次/原文），测的是 provenance 是否真的存了；若答不出，先补写入端捕获而不是加 prompt 让模型猜。
+4. **区分属性**：内容、来源、时间、地点/会话等属性分别存；尤其不要依赖“模型会顺带记住来源”；对位置/时间这类环境元数据同样用显式日志而非推断。
+5. **注意≠存储**：Agent 流程中“读过/调用过/在上下文出现过”不等于“进入长期记忆”；需要后续使用的属性必须经过显式写路径（日志、记忆条目、checkpoint）与可检索索引。
+6. **边界与验证**：来源记录解决“知道出处”，不等于内容真实（另走 VI 核验）；对记忆评测分开测“内容记得”“来源可报”“元认知知道来源不确定”。
+
+## 四、来源（2026-12-27 实拉；本组选中 X11/X14/X3–X9/M2/M4/M9–M11 + GitHub 同类）
+
+- X11 Chen & Howe (2017). *Attribute amnesia is greatly reduced with novel stimuli.* PeerJ 5:e4016（PDF 450,497B，`87b747986868`）：https://pdfs.semanticscholar.org/87b7/479868689239febab0451886943562194434.pdf
+- X14 Chen, Carlson & Wyble (2018). *Is Source Information Automatically Available in Working Memory?* Psychological Science（OSF 预印本 PDF 289,024B，`0fb15dabaabb`）：https://osf.io/z83xd/download
+- M4 Semantic Scholar 摘要（1,917B，`f2a3eff96a00`）：https://api.semanticscholar.org/graph/v1/paper/DOI:10.1177/0956797617742158?fields=title,abstract,year,authors,venue,externalIds,openAccessPdf
+- M2 OpenAlex 元数据（22,382B，`c550c5a45a8b`）：https://api.openalex.org/works/https://doi.org/10.1177/0956797617742158 ；M3 Crossref（7,283B，`5d341ed2423f`）：https://api.crossref.org/works/10.1177/0956797617742158 ；X9 PubMed XML（5,278B，`0209530ccf93`）：https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=29442592&retmode=xml
+- X3 OpenAlex / X4 Crossref：Chen & Wyble (2016) *Attribute amnesia reflects a lack of memory consolidation for attended information.* JEP:HPP 42:225–234（DOI 10.1037/xhp0000133；17,299B，`9a0593ff0a9b` / 2,379B，`4b1892853726`）：https://api.openalex.org/works/https://doi.org/10.1037/xhp0000133
+- X5 OpenAlex / X6 Crossref：Chen & Wyble (2015) *Amnesia for Object Attributes.* Psychological Science（DOI 10.1177/0956797614560648；15,188B，`b54845ad7529` / 8,998B，`8fedd91b4357`）：https://api.openalex.org/works/https://doi.org/10.1177/0956797614560648
+- M9 OpenAlex 检索（attribute amnesia，10 条/49,375 总命中；197,243B，`41285986da56`）：https://api.openalex.org/works?search=attribute%20amnesia&per-page=10
+- GitHub 同类：`PALM-Lab/AA_demo`（0★，jsPsych 复现 Chen & Wyble 2016；README 119B，`c63ae710451f`）https://raw.githubusercontent.com/PALM-Lab/AA_demo/main/README.md ；`Lixeeone/Asymmetric-Attribute-Amnesia-Simulation`（0★，MIT，仿真代码；README 659B，`c00e238759a8`）https://raw.githubusercontent.com/Lixeeone/Asymmetric-Attribute-Amnesia-Simulation/main/README.md
+- GitHub Search：`attribute amnesia` 2 仓（200，11,536B，`dac6b4410cd3`）；`attribute amnesia psychology` 0 仓；`working memory surprise test` 2 仓均为无关噪声。
+- 失败/弃用：M1 SAGE 503；M5 墨尔本 PDF 403；M6 为 HTML 非 PDF；M7 JoV 403；M8 耶鲁来源监控 PDF 为扫描件（4,911,725B，仅 26 chars）；X10 PeerJ HTML 403；X12 Nature PDF 503；X13 Psychology Today 403；均未硬重试。
+
+## 五、判重与落地
+
+- 写前全库（8,003 个文本文件；另扫近 3 日豆包 73/29/17 份、WB 0/10/0 份留痕）双键 `attribute amnesia`＝0、`属性失忆`＝0；旁查 `source monitoring` 9 处（§r775A 来源监控，长时记忆归因错误）与 `source amnesia` 0；与 §r775A 边界已显式分工，不混算。
+- **提升层**：工作流（写时 provenance 捕获与缺失标记）／可复用 Skill（来源信息检查单）／工具（意外来源测验与日志审计）。
+- **触发词**：attribute amnesia、属性失忆、属性遗忘、source amnesia、source memory、来源信息、provenance、source metadata、surprise test、working memory、来源失忆、记忆来源、来源监控。
\ No newline at end of file
diff --git a/meta/ri-retrospective/SKILL.md b/meta/ri-retrospective/SKILL.md
index 2055fe5..8e767f9 100644
--- a/meta/ri-retrospective/SKILL.md
+++ b/meta/ri-retrospective/SKILL.md
@@ -3,7 +3,7 @@ name: ri-retrospective
 description: 在任务完成或失败后做经验复盘：预期与实际对照、根因分析、跨事故聚合并提议规则/工作流改进（未授权不改核心）。适用：事后总结、教训沉淀或反复踩坑治理。不适用：正在报错的实时调试（转 wb-debug-loop）或技能库容量治理（转 knowledge-governance）。
 module: RI
 modules: RI,EI
-version: 2.72.0
+version: 2.73.0
 ---
 
 # RI · 经验复盘与持续改进（Reflection Intelligence）
@@ -471,13 +471,9 @@ Trio 三要素（事件/对象/变更代理）AND 门串成树，从最后正常
 ## 正文下沉 r1581B（见 `references/r1581B_无责复盘.md` 与 `references/kb/002.md`，零丢失）
 ## 正文下沉 r1594C（见 `references/r1594C_后见之明偏差.md` 与 `references/kb/002.md`，零丢失）
 ## r1619B · 团队反思 Team Reflexivity（正文见 `kb/002.md`；零丢失，保留路由不掉链）
-
 ## r1622B · Why-Because Analysis (WBA)（正文见 `kb/002.md`；零丢失，保留路由不掉链）
-
 ## r1624B · 扩展性学习 Expansive Learning：分析单元是活动系统不是个人错误，动力源是结构性矛盾而非疏忽（RI · 2026-12-26 实拉，6 独立域一手；全文 `references/r1624B_扩展性学习.md`）
-
 ## r1626B · 错误管理培训 EMT：主动探索＋明确错误鼓励＋元认知反思，把犯错变成可迁移经验（RI · 2026-12-26 实拉，≥5 独立域一手；全文 `references/r1626B_错误管理培训EMT.md`）
-
 ## r1632C · 最显著变化 Most Significant Change（MSC）：用故事收集变化，把「为什么选它」当数据（全文 `references/r1632C_最显著变化MSC.md`，本行仅留路由）
 ## r1634C · 病死率与死亡率讨论会 M&M Conference（全文见 `references/r1634C_病死率与死亡率讨论会MM.md`，本行仅留路由）
 ## r1636C · 热复盘与冷复盘 Hot / Cold Debriefing（全文见 `references/r1636C_热复盘与冷复盘HotColdDebriefing.md`，本行仅留路由）
@@ -497,3 +493,8 @@ Trio 三要素（事件/对象/变更代理）AND 门串成树，从最后正常
 - 独点2：证据：Keiser & Arthur 2021 元分析 61 研究/107 d（915 团队+3,499 人）总体 d=0.79，对齐目标与客观绩效回放是关键；Tannenbaum & Cerasoli 2013（46 样本/N=2,136）d=.67（约 25% 改善）；军事情境高结构更优，医疗高/低结构化相当；20 份真实 AAR 约 700 条发现、13 主题（NPF 2020）。
 - 独点3：判据＝先 25% 还原“预期 vs 实际”事实，再 25% 找差异，最后 50% 产 sustain/improve 行动项（owner+时限+验证）；会前发材料并先独立写下；主持人中立+计时/记录；AI 任务用日志/diff 当“实际”，不能拿模型自述；边界＝不替代重大事故 RCA，无心理安全/无行动闭环即退化为仪式。
 - 来源标注（2026-12-27）：https://portal.cops.usdoj.gov/resourcecenter/content.ashx/cops-w0878-pub.pdf；https://files.eric.ed.gov/fulltext/ED609070.pdf；https://z8m9c9k2.rocketcdn.me/wp-content/uploads/2010/03/U.S.-Army-AARs-Jan10.pdf；https://api.openalex.org/works/https://doi.org/10.1037/apl0000821；https://api.openalex.org/works/https://doi.org/10.1177/0018720812448394 ｜ 判重双键 `after-action review`/`AAR 4 questions` 0 命中；提升层：工作流/可复用 Skill；触发词：after-action review、AAR、行动后复盘、行动后回顾、AAR 4 questions、sustain/improve、no report cards、debrief、行动闭环。
+## r1648B · Resilience Assessment Grid（RAG）韧性评估网格：四潜力问卷 + 六档自评雷达画像，不能压成单一总分（RI · 2026-12-27 实拉，8 站一手 + GitHub 同类；全文 `references/r1648B_韧性评估网格ResilienceAssessmentGrid.md`）
+- 独点1：RAG=Hollnagel Safety-II 四潜力问卷（Respond/Monitor/Learn/Anticipate）；通用版 39 focus/64 题；六档 Excellent/Satisfactory/Acceptable/Unacceptable/Deficient/Missing；五步法=形成性问题→功能映射→子集测试→同批人复测→纵向；单组织试点 29 题/26 发/15 回（57.7%）。
+- 独点2：证据边界=医疗 scoping review 仅 4 项定量问卷（3 项加访谈）；题目数失衡例 23/6/5/3；无明确评分法、无权重、求平均聚合有问题；ED-RAG 五档约 2h/份；雷达顺序影响面积；无标准阈值；RAG 非绝对评级、仅相对轮廓快照需重复。
+- 独点3：判据=四潜力分开出题+访谈定题；同批子集纵向；报原始分布/缺失率；用雷达轮廓不压单一总分；若加权须先声明并做敏感性；结果带回参与者讨论转 2–3 行动；反模式=单次快照/压总分/换样本/照搬题目/文档代理/合规审计。
+- 来源标注（2026-12-27）：https://www.mdpi.com/2313-576X/6/4/51/htm；https://www.mdpi.com/2313-576X/6/4/51/pdf；https://pmc.ncbi.nlm.nih.gov/articles/PMC7505428/；https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0277289；https://pmc.ncbi.nlm.nih.gov/articles/PMC9635744/；https://resilienceroundup.com/issues/measuring-system-resilience-with-the-resilience-analysis-grid/ ｜ 判重双键 `Resilience Assessment Grid`/`韧性评估网格` 0 命中；提升层：工作流/可复用 Skill/工具；触发词：Resilience Assessment Grid、Resilience Analysis Grid、RAG、韧性评估网格、四潜力、respond/monitor/learn/anticipate、Safety-II、Hollnagel、radar profile。
diff --git a/meta/ri-retrospective/references/knowledge-base.md b/meta/ri-retrospective/references/knowledge-base.md
index 7f630f3..3e9bc44 100644
--- a/meta/ri-retrospective/references/knowledge-base.md
+++ b/meta/ri-retrospective/references/knowledge-base.md
@@ -28,3 +28,5 @@
 ## r1644B · Howie 八步事后调查与 Etsy 引导式复盘：校准文档前置、问 how 不问 why（正文见 `references/r1644B_Howie八步事后调查与Etsy引导式复盘.md`；零丢失，保留路由不掉链）
 
 ## r1646B · 行动后复盘 AAR：四问、25/25/50 时间分配与绩效边界（正文见 `references/r1646B_行动后复盘AAR.md`；零丢失，保留路由不掉链）
+
+## r1648B · Resilience Assessment Grid（RAG）韧性评估网格：四潜力问卷与六档雷达画像（正文见 `references/r1648B_韧性评估网格ResilienceAssessmentGrid.md`；零丢失，保留路由不掉链）
diff --git "a/meta/ri-retrospective/references/r1648B_\351\237\247\346\200\247\350\257\204\344\274\260\347\275\221\346\240\274ResilienceAssessmentGrid.md" "b/meta/ri-retrospective/references/r1648B_\351\237\247\346\200\247\350\257\204\344\274\260\347\275\221\346\240\274ResilienceAssessmentGrid.md"
new file mode 100644
index 0000000..4ed45b0
--- /dev/null
+++ "b/meta/ri-retrospective/references/r1648B_\351\237\247\346\200\247\350\257\204\344\274\260\347\275\221\346\240\274ResilienceAssessmentGrid.md"
@@ -0,0 +1,50 @@
+# r1648B · Resilience Assessment Grid（RAG）韧性评估网格：四潜力问卷 + 六档自评雷达画像，不能压成单一总分（RI · 2026-12-27 实拉）
+
+> 定位：Resilience Assessment Grid（RAG，韧性评估网格；旧名 Resilience Analysis Grid）是 Hollnagel 在 Safety-II 框架下发展的开放式结构化问卷，用四个“韧性潜力”——**Respond / Monitor / Learn / Anticipate**——描绘系统当前韧性画像，并随时间重复测量（R3；R4；R6；R9）。
+> 相邻分工：§r897B 只记录四潜力概念与 Woods 韧性四概念；§r759C FRAM 管功能共振建模、§r763C HRO 管高可靠组织、§r763C NAT 管正常事故理论；§r1634C M&M、§r1642B SEA、§r1644B Howie 管具体复盘会。本条补**RAG 工具结构、量表、实施步骤与实证局限**，不重写四潜力概念。
+
+## 一、RAG 的结构与实施
+
+- **四个潜力（R3；R4；R9）**：**Respond**（知道做什么/能对常规与突发变化启动预备行动或调整行动）、**Monitor**（知道正在发生什么，含领先/滞后指标与有效性复核）、**Learn**（不仅数事故，还要知道为何发生与为何没发生，能从成功与失败学习）、**Anticipate**（面向未来机会与威胁，使用何种专业知识、模型与假设、看多远）。
+- **通用版规模（R6；R7）**：通用 RAG 是四组开放结构化问题，含 **39 个 focus、64 个问题**（含每题的追问）；focus 是潜力的一个维度（如 Respond 下的 “event list”），一个 focus 可有多个问题。RAG 不是标准化考试，问题应结合本组织/系统的具体绩效特征、经验与文档来改写。
+- **评分档位（R9；R6）**：Hollnagel 建议六档 Likert-like 自评——**Excellent / Satisfactory / Acceptable / Unacceptable / Deficient / Missing**；具体应用会改造，如急诊 ED-RAG 用五档，且实际应用中对“excellent/satisfactory/acceptable/unacceptable/deficient”仍无公认阈值定义。
+- **Hollnagel 的五步开发法（R4 引 Safety-II in Practice）**：① 用组织经验开发形成性/诊断性问题；② 建组织功能模型并把功能映射到四潜力；③ 抽取部分员工作为子集测试、重测（无需全员）；④ 每轮迭代用**同一批员工**；⑤ 当作纵向评估工具，周期可长可短、颗粒度按需要。
+- **单组织试点例（R4）**：澳大利亚大型道路运输企业 3 个 depot，面向中层管理与主管发 26 份匿名纸质问卷，回收 15 份（57.7%）；问卷为 29 题、Yes/No/Unknown 三选；按四潜力画雷达图并汇总为百分比。作者强调这是单组织探索性试点，价值在提供改进对话的基线，不是普适常模。
+- **实施形态（R9）**：RAG 本身被视为一种持续 monitoring——持续问、按层级/多视角问、用雷达图看轮廓；不是一次性打分；Hollnagel 明确警告不要把问题加权成一个单一数字（问题未赋权、各档位间距也不等）。
+- **GitHub 同类实现边界（X1；GH4）**：`ResilienceEngineers/RAG` 的单文件 `index.html` 是四潜力各 5 个 focus、共 20 个 focus 的简化演示，六档按 5–0 打分并画雷达图；不是完整 39 focus/64 题量表，仅作交互实现参考。
+
+## 二、证据与局限
+
+- **试点可行性（R4）**：证明中层管理者可用简化 RAG 产出四潜力雷达图与行动建议；作者建议把问卷回答当“组织当前状态的快照”与改进起点，而非已验证的因果绩效指标。
+- **范围综述（R8，医疗场景 RAG 研究）**：多数研究用定性方法或文献综述来开发/应用 RAG；仅 **4 项**研究用定量问卷评估韧性绩效，其中 3 项又补充访谈。四潜力题目数量常严重不均（如某研究 respond 23 题、monitor 6 题、learn 5 题、anticipate 3 题）；**没有明确方法规定如何定义与评分答案**，把题目求平均汇总被指为“若无统计分析则成问题”的做法；RAG 不规定四潜力权重。
+- **ED-RAG 经验（R6）**：通用版 39 focus/64 题，急诊改造版 v5 调查仍耗时约 **2 小时**；雷达图固定了各 focus 与四潜力顺序以保证可重复，但**画图顺序本身会影响面积值**，从而影响潜力分与系统分；无标准阈值定义；RAG 不提供系统能力的绝对评级，只是可比较不同潜力轮廓的相对评估支持工具；是特定条件下的快照，必须多次重复跟踪。
+- **实施风险（R9 评述）**：把题目锚定在文档上容易滑向“系统文档写得多好”而非“韧性实际如何”；调查测的是受访者对系统运作的感知/理解，不是单一客观真相；结果不直接告诉该做哪些干预；需要先访谈利益相关者以帮助出题，并在结果出来后与参与者讨论，才可能转成系统级改进。
+- **反模式**：把四潜力压成一个总分/排名；不做权重与统计就求平均；拿单次快照当系统韧性结论；不同轮次换受访群体；问题照搬通用版不结合场景；以文档检查代替行为证据；把 RAG 当合规审计或事故追责工具。
+
+## 三、可用判据（复盘/评估检查单）
+
+1. **先定边界与目的**：明确评估的是哪一层系统（团队/项目/组织/某类任务），以及要支持学习、改进优先级还是纵向跟踪；RAG 不是绝对评级。
+2. **四潜力分开取样**：围绕 Respond/Monitor/Learn/Anticipate 各写具体行为题；先做少量访谈/工作坊把问题落到本系统真实活动与证据；记录每题对应 focus 与题目数，避免某潜力只有 2–3 题而另一潜力 20+ 题。
+3. **量表与“缺失”单列**：预定义 5 或 6 档锚点（含 Missing/Unknown）；让受访者按行为/证据而非文档有无作答；保留原始分布与缺失率，不只报均值。
+4. **小样本纵向而非全员普查**：选能代表不同视角的子集（如中层+一线+支撑），**每轮同一批人**；记回收率与受访画像；初始轮与后续轮次用同样题项/顺序并保留版本。
+5. **画雷达轮廓，不压单一总分**：四轴/多 focus 雷达图展示轮廓与差距；若必须加权汇总，预先声明权重与统计方法并做敏感性分析；画图顺序固定且报告其影响。
+6. **产出改进对话而非结论**：把轮廓、分歧与 Missing 项带回参与者讨论，区分“感知差距”“指标盲区”“文档化偏差”；选 2–3 个可验证改进行动，下一轮复测；AI/agent 系统可用四潜力做复盘仪表：能否响应、监控到什么、从失败/成功学到什么、对未来有何假设与预警。
+
+## 四、来源（2026-12-27 实拉；本组选中 R3/R4/R6/R7/R8/R9 + GitHub 同类）
+
+- R3 Klockner & Meredith (2020). *Measuring Resilience Potentials: A Pilot Program Using the Resilience Assessment Grid.* Safety 2020, 6(4), 51（HTML 492,207B，`c66240142ea4`）：https://www.mdpi.com/2313-576X/6/4/51/htm
+- R4 同文 PDF（1,843,286B，`3242b523ece9`）：https://www.mdpi.com/2313-576X/6/4/51/pdf
+- R6/PMC7505428（ED-RAG 开发与应用；HTML 203,950B，`429c0cc1890d`）：https://pmc.ncbi.nlm.nih.gov/articles/PMC7505428/
+- R7/PLOS ONE 2022（RAG 医疗 scoping review；HTML 194,013B，`dc5883d04362`）：https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0277289
+- R8 PMC9635744（同综述；HTML 268,066B，`305422d04f1e`）：https://pmc.ncbi.nlm.nih.gov/articles/PMC9635744/
+- R9 Thai Wood, *Measuring System Resilience with the Resilience Analysis Grid*（Resilience Roundup；HTML 26,223B，`87263e41f76d`）：https://resilienceroundup.com/issues/measuring-system-resilience-with-the-resilience-analysis-grid/
+- R11 OpenAlex 元数据（27,181B，`77e3527ad403`）：https://api.openalex.org/works/https://doi.org/10.1371/journal.pone.0277289 ；R12 Crossref（16,635B，`d7f584ce426a`）：https://api.crossref.org/works/10.1371/journal.pone.0277289
+- GitHub 同类：`ResilienceEngineers/RAG` 单文件 `index.html` 实现四潜力自评与雷达图（Index 41,500B，`1362843ee8ef`，镜像同 SHA1）：https://raw.githubusercontent.com/ResilienceEngineers/RAG/main/index.html ；仓库页 175,810B，`cac3f37930f7`：https://github.com/ResilienceEngineers/RAG
+- GitHub Search：`resilience assessment grid` 5 仓（200，33,550B，`02c7d113f743`，含上述仓库与电网类噪声）；`resilience analysis grid` 29 仓（多为电网，200，58,985B，`eed49759a9e3`）；`resilience engineering questionnaire` 0 仓（200，55B，`119407a3b745`）。
+- 失败/弃用：R1 `erikhollnagel.com` 返回 200 但已是无关博彩垃圾页（400,174B，`6ef409340aa3`），**弃用不采信**；R2 ARPANSA PDF 超时 000；R10 Wiley 403（5,287B，`5fd23c51abc2`）；均未硬重试。
+
+## 五、判重与落地
+
+- 写前全库（8,003 个文本文件；另扫近 3 日豆包 73/29/17 份、WB 0/10/0 份留痕）双键 `Resilience Assessment Grid`＝0、`韧性评估网格`＝0；旁查 `Resilience Analysis Grid` 0；`四潜力` 4 处为 §r897B 概念记录（无 RAG 工具/39 focus/64 题/六档/不可汇总），已显式分工。
+- **提升层**：工作流（四潜力复盘/纵向评估）／可复用 Skill（RAG 出题、量表、雷达画像与复测检查单）／工具（雷达轮廓与缺失率看板）。
+- **触发词**：Resilience Assessment Grid、Resilience Analysis Grid、RAG、韧性评估网格、韧性分析网格、四潜力、four potentials、respond、monitor、learn、anticipate、Safety-II、resilience potentials、Hollnagel、radar profile、Missing rating。
\ No newline at end of file
diff --git "a/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md" "b/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
index 118b0de..1ebefc2 100644
--- "a/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
+++ "b/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
@@ -24,7 +24,7 @@
 ### EI 执行｜计划/约束/复用/验收（18 个主模块技能）
 
 - `engineering/agent-event-wiring` · 1.18.37 · 标签 EI
-- `engineering/ei-reliability` · 3.98.0 · 标签 EI,VI
+- `engineering/ei-reliability` · 3.99.0 · 标签 EI,VI
 - `engineering/execution-intelligence` · 1.12.0 · 标签 EI
 - `engineering/improve-codebase-architecture` · 1.12.2 · 标签 EI,TI
 - `engineering/to-tickets` · 1.3.1 · 标签 EI
@@ -58,13 +58,13 @@
 ### RI 复盘｜经验/根因/改进（3 个主模块技能）
 
 - `engineering/wb-debug-loop` · 1.471.16 · 标签 RI,TI
-- `meta/ri-retrospective` · 2.72.0 · 标签 RI,EI
+- `meta/ri-retrospective` · 2.73.0 · 标签 RI,EI
 - `research/citation-fabrication-guard` · 1.1.2 · 标签 RI,KI
 
 ### MI 记忆｜长期记忆治理（3 个主模块技能）
 
 - `meta/knowledge-governance` · 1.22.13 · 标签 MI,KI
-- `meta/mi-memory` · 1.20.0 · 标签 MI,AI
+- `meta/mi-memory` · 1.21.0 · 标签 MI,AI
 - `meta/personal-ai-os` · 3.5.2 · 标签 MI,AI
 
 ### KI 知识｜知识组织/检索/写作产出（31 个主模块技能）
diff --git a/module-memory/EI/MEMORY.md b/module-memory/EI/MEMORY.md
index d029c0d..8450eea 100644
--- a/module-memory/EI/MEMORY.md
+++ b/module-memory/EI/MEMORY.md
@@ -192,3 +192,6 @@
 - ｜2026-12-27｜engineering/ei-reliability v3.98.0（r1646A）｜ROC 把故障当常态：A=MTTF/(MTTF+MTTR)，优化 MTTR 而非只涨 MTTF；六技术=恢复实验/在线诊断/分区/可逆撤销/纵深防御/冗余+fail-fast；microreboot 分离进程恢复与数据恢复，前提供组件隔离、无状态或状态外置 crash-safe 事务存储、资源走平台、调用重试幂等｜证据：USENIX OSDI2004 + UC Berkeley TR + IEEE Computer 2004 + arXiv cs/0406005/0403007；落 §r1646A 独点1
 - ｜2026-12-27｜engineering/ei-reliability v3.98.0（r1646A）｜OSDI 2004 原型：单 EJB 微重启 411–601ms vs 全应用 7,699ms vs JVM/JBoss 19,083ms；8 节点集群 162 vs 2,280 失败请求；端到端失败请求 −65%、感知停机 −78%；稳态吞吐损失 <1%；会话外置吞吐降 <2% 且延迟不可感知｜证据：E1 Table3/§5 + E2 摘要 + E3 摘要 + E5；落 §r1646A 独点2
 - ｜2026-12-27｜engineering/ei-reliability v3.98.0（r1646A）｜判据＝先拆 MTTR（组件→进程→整机 failover）并设每级阈值/升级次数/总超时；核对数据一致性、外部资源回收、失败请求/升级率/复发率；边界=修不了 JVM/下层故障、跨组件非原子共享状态、长流程；反模式=全量重启当第一反应、状态不外置直接套、恢复快当不丢数据｜证据：E1/E4/E5；落 §r1646A 独点3
+｜2026-12-27｜engineering/ei-reliability v3.99.0（r1648A）｜B³ bounded black-box crash testing 不改文件系统代码，在有限空间穷举 1–3 个核心操作负载，只在 fsync/fdatasync/sync 持久化点后崩；CrashMonkey 记录块 IO+checkpoint→COW 块设备做崩溃快照与 oracle→AutoChecker 对照已持久化文件/元数据；ACE 自动生成负载并补参数依赖｜证据：OSDI 2018 Mohan et al. + CrashMonkey README/项目页 + USENIX slides；落 §r1648A 独点1
+｜2026-12-27｜engineering/ei-reliability v3.99.0（r1648A）｜5 年 26 个 Linux 崩溃一致性 bug 中 24 个可用 ≤3 个核心操作复现，xfstests 482 项仅 26 项（5%）为崩溃一致性测试；B³ 复现 24/26、跨 7 内核版本；新发现 10 个 bug（btrfs 8/F2FS 2，7 个自 2014，4 个补丁）+ FSCQ 1 个；3.37M 负载在 65 机两天跑完（2866 机分钟），平均 4.6s 出 bug 报告｜证据：OSDI 2018 Table 4/5 + Vault slides + README；落 §r1648A 独点2
+｜2026-12-27｜engineering/ei-reliability v3.99.0（r1648A）｜判据=列所有持久化点→逐点注入崩溃→oracle 对照“已承诺持久化”的文件内容与元数据→保留 1–3 步确定性回归；边界=sound but incomplete、不崩系统调用中途/不重排 IO、假设 journal/COW 核心正确、不测未显式持久化的迟到丢失、黑盒不定位代码行；反模式=拿 fsync 成功/xfstests 全绿/fsck 通过当崩溃一致性已证｜证据：E1 §4.4 + E4/E6；落 §r1648A 独点3
diff --git a/module-memory/MI/MEMORY.md b/module-memory/MI/MEMORY.md
index fe5e3ef..adde85d 100644
--- a/module-memory/MI/MEMORY.md
+++ b/module-memory/MI/MEMORY.md
@@ -311,3 +311,6 @@
 - ｜2026-12-27｜meta/mi-memory v1.20.0（r1646C）｜drawing effect=把待记词/概念自己画出来优于书写/想象/看图片/列语义特征/描摹；Wammes 2016 七实验排除深加工、视觉意象、图片优势，限时/长列表仍有效（M2：短至4s也有效）；机制=语义/视觉/运动多成分整合，转述在定义材料上可相当｜证据：QJEP 69(9) + Current Directions 2018；落 §r1646C 独点1
 - ｜2026-12-27｜meta/mi-memory v1.20.0（r1646C）｜M4 元分析 65 文献/110 效应量/7,921 人：总体 d=.65，老年>其他年龄、简单词>复杂文本、有训练>最少指导、手指屏绘>笔/鼠标；T7 反例 n=91 术语+定义纯列三组无差异；T8 代价：画图提高 hits 也提高 DRM 关键诱饵假报（vs 列特征假报更低）｜证据：心理发展与教育 40(1) + Empirical Studies of the Arts + QJEP 73(2)；落 §r1646C 独点2
 - ｜2026-12-27｜meta/mi-memory v1.20.0（r1646C）｜判据＝离散词/短概念用4–60s自画草图（不评画技、不拿看现成图替代），复杂文本以转述/讲解为主；验收同时看延迟自由回忆与再认辨别（hits与false alarm分报）；反模式=无条件 drawing effect、只测即时记忆、把人类效应直接套到 AI 权重｜证据：T6/M2/T8/M4/T7；落 §r1646C 独点3
+｜2026-12-27｜meta/mi-memory v1.21.0（r1648C）｜attribute amnesia 属性失忆=刚注意并使用过的属性，在意外测验中报告不出；是未巩固进工作记忆，不是没看见或事后遗忘；位置属性较特权（意外题 0.76 vs 颜色 0.48）；2016 实验强制保持关键属性几百毫秒可大幅减弱/消除｜证据：Chen & Wyble 2015/2016 + Chen & Howe 2017 PeerJ + Chen/Carlson/Wyble 2018；落 §r1648C 独点1
+｜2026-12-27｜meta/mi-memory v1.21.0（r1648C）｜PeerJ 2017 四实验：熟悉颜色 p<.001、重复动物 p=.001，独特动物 p=.02 大幅减弱/可能消除；2018 来源信息实验每组 20 人：不一致组错误 40%（8/20）vs 一致组 10%（2/20），χ²(1,N=40)=4.800 p=.028 φ=.35，8 名错报者 6 名（75%）来源归错；预试 2–3%，控制降到 5% 或更低；来源格式常未自动存入 WM｜证据：PeerJ 5:e4016 Table 1 + OSF 预印本 Exp1；落 §r1648C 独点2
+｜2026-12-27｜meta/mi-memory v1.21.0（r1648C）｜判据=写时存 provenance（URL/文件/工具/会话/时间/引用片段或 hash）与内容分字段；来源缺失标 unverified；用意外来源测验审计；内容/来源/时间/会话等属性分开存；注意≠存储；边界=来源记录≠内容真实，与 §r775A 来源监控分工；反模式=从摘要反推来源/拿置信当来源完整｜证据：X11/X14/M2/M4 + 判重基线；落 §r1648C 独点3
diff --git a/module-memory/RI/MEMORY.md b/module-memory/RI/MEMORY.md
index 0658138..27c02c4 100644
--- a/module-memory/RI/MEMORY.md
+++ b/module-memory/RI/MEMORY.md
@@ -306,3 +306,6 @@
 - ｜2026-12-27｜meta/ri-retrospective v2.72.0（r1646B）｜AAR 四问＝预期/实际/差异原因/下次怎么办；美陆军时间预算 25%/25%/50%；参与者发言约 75%，无责（no report cards/no reprisals）、主持人不主导；正式组织级≥4h、团队约2h、非正式可15min，但宜事件后1–2周内且不可草率｜证据：Garvin 2000 摘录 + National Comprehensive Center AAR Guide；落 §r1646B 独点1
 - ｜2026-12-27｜meta/ri-retrospective v2.72.0（r1646B）｜Keiser & Arthur 2021：61 研究/107 d、915 团队+3,499 人，总体 d=.79；对齐目标/结果与客观绩效回放是调节因素，自引导+团队对齐/客观媒体更佳；军事高结构更优、医疗高/低相当；Tannenbaum & Cerasoli 2013：46 样本/N=2,136，debrief d=.67≈25%提升；NPF 20 份 AAR≈700 条发现/13 主题｜证据：JAP 106(7) + Human Factors 55(1) + COPS PDF；落 §r1646B 独点2
 - ｜2026-12-27｜meta/ri-retrospective v2.72.0（r1646B）｜判据＝先25%还原预期vs实际事实、再25%找差异、最后50%产 sustain/improve 行动项（owner+时限+验证）；会前发材料并先独立写；中立主持人+计时/记录；AI 任务用日志/diff 当实际不拿模型自述；边界=不替代重大事故 RCA，无心理安全/无行动闭环即仪式｜证据：R3/R4/R5 + T4/T5/T11/T12；落 §r1646B 独点3
+｜2026-12-27｜meta/ri-retrospective v2.73.0（r1648B）｜RAG=Hollnagel Safety-II 四潜力问卷（Respond/Monitor/Learn/Anticipate），旧名 Resilience Analysis Grid；通用版 39 focus/64 题；六档 Excellent/Satisfactory/Acceptable/Unacceptable/Deficient/Missing；五步法=形成性问题→功能映射→子集测试→同批人复测→纵向；试点 29 题、26 发 15 回（57.7%）｜证据：Safety 2020 6(4):51 Klockner & Meredith + PMC7505428 + Resilience Roundup；落 §r1648B 独点1
+｜2026-12-27｜meta/ri-retrospective v2.73.0（r1648B）｜证据边界：医疗 scoping review 仅 4 项用定量问卷（3 项加访谈），多数定性/文献综述；题目数失衡例 23/6/5/3；无明确评分法、无权重、求平均聚合有问题；ED-RAG 五档约 2h/份；雷达顺序影响面积；无标准阈值；RAG 不提供绝对评级，只是相对轮廓快照需重复｜证据：PLOS ONE 2022/PMC9635744 + PMC7505428 + R9；落 §r1648B 独点2
+｜2026-12-27｜meta/ri-retrospective v2.73.0（r1648B）｜判据=四潜力分开出题并用访谈定题；同批子集纵向复测；报原始分布与缺失率；用雷达轮廓不压单一总分；若加权须先声明并做敏感性分析；结果带回参与者讨论转 2–3 个行动；反模式=单次快照当结论/压总分排名/换样本/照搬题目/文档检查代理/合规审计；与 §r897B 四潜力概念分工｜证据：R4 五步法 + R8 + R6 + R9；落 §r1648B 独点3
-- 
2.34.1
```
