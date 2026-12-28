# r1653 学习轮交接记录

- 轮号：r1653
- 日期：2026-12-27（UTC+8）
- 仓库：luotiandong799-coder/AI-Skills（本地 `/home/user/Doubao/chats/auto-learn/AI-Skills`）
- Commit：`fb76d14e50d4b3eadf2aa886e70e58bfb936a478`
- Author: doubao <doubao@local>
- Date: Sun Dec 27 18:50:19 2026 +0800
- Subject: learn(r1653): BalkePearl与先知不等式与确定性仿真测试 3独点
- 规模：17 files changed, 442 insertions(+), 24 deletions(-)（13 改 + 4 新）
- 模块：TI / DI / EI（r1652 特殊轮 KI/MI/SI 后从顺序头取）
- 轮号说明：开工时 HEAD 为 `c69421e`（r1651），研究期间并发任务提交 r1652（`3a98617`），本轮顺延 r1653，未改 r1652 产物
- 证据目录：`/home/user/Doubao/chats/auto-learn/r1653_sources/`（68 次网页/PDF/API、GitHub Search 13 查询/14 次、GitHub 同类 26 条、脚本/原件/TSV/判重基线；未入仓）
- Patch：`/home/user/Doubao/chats/auto-learn/r1653.patch`（`git format-patch -1 --stdout fb76d14e50d4b3eadf2aa886e70e58bfb936a478`，125,838 B）
- 推送：`GIT_TERMINAL_PROMPT=0 git push origin main` 仅尝试 1 次，exit 128（`fatal: could not read Username for 'https://github.com': terminal prompts disabled`）；无 GitHub 写凭据，停止、不重试、不强推。**待本机实例/WB 并入**；本提交位于本地 main，`origin/main..commit` 领先 25 个提交（含并发轮次）。

## 改动文件清单（git show --name-status）

```
M	"00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
M	"00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
M	"_toc/\345\217\230\346\233\264\350\256\260\345\275\225/2026-12_p5.md"
M	engineering/ei-reliability/SKILL.md
M	engineering/ei-reliability/references/knowledge-base.md
A	"engineering/ei-reliability/references/r1653C_\347\241\256\345\256\232\346\200\247\344\273\277\347\234\237\346\265\213\350\257\225DeterministicSimulationTesting.md"
A	"memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1653_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_EI_BalkePearl\344\270\216\345\205\210\347\237\245\344\270\215\347\255\211\345\274\217\344\270\216\347\241\256\345\256\232\346\200\247\344\273\277\347\234\237\346\265\213\350\257\225.md"
M	meta/di-decision-tradeoff/SKILL.md
M	meta/di-decision-tradeoff/references/knowledge-base.md
A	"meta/di-decision-tradeoff/references/r1653B_\345\205\210\347\237\245\344\270\215\347\255\211\345\274\217ProphetInequality.md"
M	meta/ti-critical-reasoning/SKILL.md
M	meta/ti-critical-reasoning/references/knowledge-base.md
A	"meta/ti-critical-reasoning/references/r1653A_BalkePearl\351\203\250\345\210\206\350\257\206\345\210\253\350\276\271\347\225\214.md"
M	"module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
M	module-memory/DI/MEMORY.md
M	module-memory/EI/MEMORY.md
M	module-memory/TI/MEMORY.md
```

## 收尾机检

| 检查 | 结果 |
|---|---|
| `python3 _tools/skill_gap_audit.py` | exit 0；126 个 SKILL.md，硬缺口 0，软告警 0；frontmatter/name/description/本地引用/重复标题/KB 同步通过 |
| `python3 _tools/module_classify.py --check` | exit 0；十三模块主标签 126 个 / 全库 126 个 SKILL.md |
| `python3 _tools/verify_skill_index.py` | exit 0；126 技能；§3/§4/附录C 三表 missing=0 phantom=0 版本不符=0；8 类归档/description/旧路径全通过 |
| `python3 _tools/two_layer_audit.py --staged` | exit 0；扫描 7170 个 md，已拆自洽 2 个，HARD 0 / WARN 0 |
| `git diff --cached --check` | exit 0；通过 |

- 版本：`meta/ti-critical-reasoning` 2.29.0→2.30.0；`meta/di-decision-tradeoff` 1.60.0→1.61.0；`engineering/ei-reliability` 3.99.0→4.0.0。
- SKILL.md 行数：TI 500、DI 372、EI 500（均 ≤500）。
- 均未落地豆包自留地（`wb-execute-discipline` / `wb-context-compressor` 0 改动）。

## 留痕全文

# 豆包学习轮 r1653 留痕（2026-12-27）· TI / DI / EI · 三轮实拉

- 轮号：**r1653**（写前 r1652；并发说明：开工时 HEAD 为 `c69421e` r1651，研究期间另一任务提交 r1652 `3a98617`，故顺延为 r1653，未改 r1652 产物）
- 日期目录：`memory/co-learn/doubao/2026-12-27/`
- 触发：TaskID `19235033904642`（定时任务；用户原话「现在试试 然后把自动学习任务启动」——换号继承后恢复豆包侧自动学习）
- 仓库/HEAD：`/home/user/Doubao/chats/auto-learn/AI-Skills`，写前 `3a98617`（`main`，r1652；本地领先 `origin/main` 24 个提交）
- 模块轮转：固定顺序 `TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI`（KI 论文域排除）；r1652 为特殊轮 KI/MI/SI，本轮从顺序头跳过已用项，取 **TI / DI / EI**
- 预读：`00_做前预读_共学三方纪律.md`（本体）、`memory/co-learn/doubao/00_做前预读_指针.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_换号继承_先读我.md`、r1648 留痕（格式模板）、r1652 留痕（避让）
- 证据目录：`/home/user/Doubao/chats/auto-learn/r1653_sources/`（脚本、原始响应、提取文本、TSV 与判重基线；未入仓）

## 一、判重基线（写前）

- 扫描时点：`2026-12-27T18:34:58+08:00`；写前 HEAD `3a98617`。
- 全库受控文本文件：**1,239** 个（md/txt/json/py/yml/yaml/toml，首 4KB 无 NUL）。
- 近 3 日留痕扫描：豆包 `2026-12-25: 73 / 2026-12-26: 29 / 2026-12-27: 22`；workbuddy `0 / 10 / 0`。
- 写前双键全库 `git grep -I -i -w -l -F`：

| 模块 | 独点双键 A | 命中 | 独点双键 B | 命中 |
|---|---|---:|---|---:|
| TI | `Balke-Pearl` / `Balke–Pearl` | 0 / 0 | `partial identification` / `部分识别` | 0 / 0 |
| DI | `prophet inequality` | 0 | `先知不等式` | 0 |
| EI | `deterministic simulation testing` | 0 | `FoundationDB` / `TigerBeetle` / `VOPR` | 0 / 0 / 0 |

- 邻近/旁查边界：`Manski` 9 处仅作 §r758A 外部有效性提及/材料名，无专节；`prophet secretary` 0、`secretary problem`/秘书问题已有 §r1537A、`Pandora` 已有 §r1647B（相邻分工）；`crash consistency` 3 处为 §r1648A CrashMonkey（持久化点崩溃，与全系统 DST 分工）；`deterministic` 有命中但非 DST 专节。

## 二、信源实拉表（逐站 URL / HTTP / 字节 / SHA1 前 12）

### 2.1 网页/PDF/API 实拉（68 次；200×55、403×5、404×4、503×3、000×1）

| ID | URL | HTTP | Bytes | SHA1 前12 | 判定/用途 |
|---|---|---:|---:|---|---|
| T1 | https://ftp.cs.ucla.edu/pub/stat_ser/r199-jasa.pdf | 200 | 999259 | `c3e4a17d2644` | 200 扫描版无文本层（同文T2） |
| T2 | https://escholarship.org/uc/item/3jq067x8.pdf | 200 | 217510 | `b64ab1083cde` | **核心** Balke–Pearl 1997 全文 PDF |
| T3 | https://pmc.ncbi.nlm.nih.gov/articles/PMC6752717/ | 200 | 341029 | `8808978ee25e` | **核心** Swanson 综述/Medicaid 例 |
| T4 | https://academic.oup.com/jrsssb/advance-article/doi/10.1093/jrsssb/qkaf028/8151397 | 403 | 5380 | `b5cc201420e1` | 失败 403 |
| T5 | https://vyasenov.github.io/blog/treatment-effects-bounds.html | 200 | 50390 | `eb18b85204a1` | **核心** 方法博客（二手核对） |
| T6 | https://www.nber.org/papers/t0263.pdf | 403 | 424 | `5a6ed5d60b58` | 失败 403 |
| T7 | https://www.nber.org/system/files/working_papers/t0259/t0259.pdf | 403 | 425 | `fb41bc03f4a3` | 失败 403 |
| T8 | https://arxiv.org/pdf/2509.01622v1 | 200 | 2040423 | `44b38f45ef46` | **核心** concATE 有限样本修正 |
| T9 | https://arxiv.org/pdf/1301.7400.pdf | 200 | 334500 | `57d1dc52edae` | Manski 相关非 1990 原文（未核心） |
| T10 | https://eml.berkeley.edu/symposia/nsf99/papers/horowitz.pdf | 200 | 104115 | `948ad7ff478d` | Manski 相关非 1990 原文（未核心） |
| T11 | https://api.openalex.org/works/https://doi.org/10.1080/01621459.1997.10473615 | 200 | 22322 | `175a2911ba59` | 误 DOI 他文（弃用） |
| T12 | https://api.crossref.org/works/10.1080/01621459.1997.10473615 | 200 | 10962 | `d791d961f401` | 误 DOI 他文（弃用） |
| T13 | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1080/01621459.1997.10473615?fields=title,abstract,year,authors,venue,externalIds,openAccessPdf | 200 | 960 | `bdcf17b52499` | 误 DOI 他文（弃用） |
| T14 | https://api.openalex.org/works/https://doi.org/10.2307/2006600 | 404 | 83 | `ea42712bd77f` | 失败 404 |
| T15 | https://api.crossref.org/works/10.2307/2006600 | 404 | 19 | `6f076ba65fe5` | 失败 404 |
| D1 | https://www.kiragoldner.com/teaching/DS574/fall26/L11.pdf | 200 | 190295 | `855ab7441a78` | **核心** Goldner L11 讲义 |
| D2 | https://arxiv.org/pdf/1201.04764 | 200 | 428024 | `465d6b5979fe` | **核心** Kleinberg–Weinberg 原论文 |
| D3 | https://projecteuclid.org/journals/annals-of-probability/volume-12/issue-4/Comparison-of-Threshold-Stop-Rules-and-Maximum-for-Independent-Nonnegative/10.1214/aop/1176992251.pdf | 200 | 1159 | `e7968efcf7ed` | 反爬页（弃用） |
| D4 | https://arxiv.org/pdf/1702.03985 | 200 | 175842 | `36bda703ddfb` | 误配数学分析论文（弃用） |
| D5 | https://arxiv.org/pdf/2602.17358v1 | 200 | 701657 | `d019780b6e29` | **核心** 保守预测论文 |
| D6 | https://arxiv.org/html/2612.26657v1 | 200 | 4318828 | `6fc47a85bc98` | **核心** sharp prophet secretary |
| D7 | https://arxiv.org/pdf/2610.24711 | 200 | 656646 | `ff75e3ac917e` | **核心** mean-only 论文 |
| D8 | https://arxiv.org/html/2409.07719v1/ | 200 | 509310 | `6a37f0df022e` | 相邻背景未采用 |
| D9 | https://api.openalex.org/works/https://doi.org/10.1214/aop/1176992251 | 404 | 90 | `d882ff7d682b` | 失败 404 |
| D10 | https://api.crossref.org/works/10.1214/aop/1176992251 | 404 | 19 | `6f076ba65fe5` | 失败 404 |
| D11 | https://api.openalex.org/works/https://doi.org/10.1145/2229012.2229065 | 200 | 16051 | `737a507aa540` | 误 DOI 他文（弃用） |
| D12 | https://api.crossref.org/works/10.1145/2229012.2229065 | 200 | 9777 | `47e137f09b7b` | 误 DOI 他文（弃用） |
| D13 | https://arxiv.org/abs/1702.03985 | 200 | 39741 | `fb692d9a218b` | D4 摘要页（误配） |
| E1 | https://docs.tigerbeetle.com/about/vopr/ | 200 | 410 | `986ee5d0f2c3` | 410B 跳转页（弃用） |
| E2 | https://tigerbeetle.com/blog/2023-07-11-we-put-a-distributed-database-in-the-browser/ | 200 | 21480 | `816151fcef82` | **核心** TigerBeetle VOPR 博客 |
| E3 | https://apple.github.io/foundationdb/testing.html | 200 | 16884 | `8db3e3ec0d32` | **核心** FDB 测试官方文档 |
| E4 | https://cacm.acm.org/magazines/2023/6/273229-foundationdb-a-distributed-key-value-store/fulltext | 403 | 45066 | `a41be887671e` | 失败 403 |
| E5 | https://transactional.blog/simulation/buggify | 200 | 24566 | `dcc307aff6c4` | **核心** BUGGIFY 机制专文 |
| E6 | https://antithesis.com/docs/resources/deterministic_simulation_testing/ | 200 | 146755 | `c2e369074643` | **核心** Antithesis DST 文档 |
| E7 | https://www.antithesis.com/blog/deterministic_hypervisor/ | 200 | 123281 | `ed20c768c0b4` | **核心** 确定性 hypervisor 原理 |
| E8 | https://www.antithesis.com/product/what_is_antithesis/ | 200 | 470966 | `d1baf1787c7a` | Antithesis 产品页（背景） |
| E9 | https://github.com/madsim-rs/madsim | 200 | 261002 | `c4a4c8d67770` | madsim 仓库页（配 E10） |
| E10 | https://raw.githubusercontent.com/madsim-rs/madsim/main/README.md | 200 | 3768 | `12ba311cd234` | **核心** madsim README |
| E11 | https://github.com/tokio-rs/turmoil | 200 | 240174 | `23dc3ad7872d` | turmoil 仓库页（配 E12） |
| E12 | https://raw.githubusercontent.com/tokio-rs/turmoil/main/README.md | 200 | 3396 | `88388094bdd2` | **核心** turmoil README |
| E13 | https://github.com/awslabs/shuttle | 200 | 273708 | `b7bbd0bed537` | shuttle 仓库页（配 E14） |
| E14 | https://raw.githubusercontent.com/awslabs/shuttle/main/README.md | 200 | 3534 | `3affae384e94` | **核心** shuttle README |
| E15 | https://raw.githubusercontent.com/apple/foundationdb/main/contrib/TestHarness2/test_harness/run.py | 200 | 50405 | `451897583cdb` | FDB TestHarness 代码（背景） |
| E16 | https://forums.foundationdb.org/t/how-are-you-testing-your-layers/3324/7 | 200 | 216814 | `949f810dc371` | FDB 论坛（背景） |
| E17 | https://lucioduran.com/blog/deterministic-simulation-testing-tigerbeetle | 503 | 91 | `24b9a495b95c` | 失败 503 |
| E18 | https://kindatechnical.com/testing-non-deterministic-systems/testing-non-deterministic-distributed-systems.html | 200 | 123766 | `1ab7bedd3b08` | 第三方介绍（背景） |
| E19 | https://github.com/apple/foundationdb | 200 | 370402 | `aea2af2711d5` | FDB 仓库页 |
| E20 | https://cockroachlabs.com/blog/demonic-nondeterminism/ | 200 | 322092 | `3660fd262b96` | **核心** Cockroach 复现案例 |
| E21 | https://stripe.com/cn/sessions/2025/testing-the-paradigm-shift-to-full-system-simulations | 200 | 454202 | `d55b7278a370` | **核心** Stripe Testing 2.0 五步 |
| D14 | https://cs.brown.edu/courses/cs1951k/lectures/2020/prophet_inequality.pdf | 503 | 98 | `9d435e55b549` | 失败 503 |
| D15 | http://paulduetting.com/slides/prophets-summer-school-pt1.pdf | 200 | 862417 | `877e0c686896` | **核心** 暑期学校讲义/常数表 |
| D16 | https://dl.acm.org/doi/pdf/10.1145/3331033.3331039 | 403 | 5292 | `415c963d441a` | 失败 403 |
| D17 | https://www.math.mcgill.ca/gsams/drp/papers/papers2024/A-Prophet-Inequality.pdf | 000 | 0 | `-` | 失败 000 DNS |
| D18 | https://arxiv.org/abs/1201.04764 | 200 | 42475 | `3b438c91df0e` | D2 摘要页 |
| E22 | https://docs.tigerbeetle.com/concepts/safety/ | 503 | 91 | `24b9a495b95c` | 失败 503 |
| E23 | https://tigerbeetle.com/blog/2023-07-11-we-put-a-distributed-database-in-the-browser/ | 200 | 21480 | `816151fcef82` | 与 E2 同 SHA1（重复） |
| E24 | https://apple.github.io/foundationdb/ | 200 | 9379 | `f17af6f8730e` | FDB 首页（背景） |
| E25 | https://www.foundationdb.org/files/fdb-paper.pdf | 200 | 1053117 | `2e2a31b0bb5c` | **核心** FDB SIGMOD 2023 论文 |
| T11b | https://api.openalex.org/works/https://doi.org/10.1080/01621459.1997.10474074 | 200 | 18695 | `1bc3d31813f9` | 元数据核验 |
| T12b | https://api.crossref.org/works/10.1080/01621459.1997.10474074 | 200 | 4966 | `7e2d76969beb` | 元数据核验 |
| T13b | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1080/01621459.1997.10474074?fields=title,abstract,year,authors,venue,externalIds,openAccessPdf | 200 | 958 | `9b2993f23baf` | 元数据核验 |
| T16 | https://api.crossref.org/works?query.bibliographic=Nonparametric%20Bounds%20on%20Treatment%20Effects%20Manski%201990&rows=3 | 200 | 10224 | `41b730ba802c` | 检索未命中（未用） |
| D11b | https://api.openalex.org/works/https://doi.org/10.1145/2213977.2213991 | 200 | 14502 | `6e147b3701c3` | D2 元数据核验 |
| D12b | https://api.crossref.org/works/10.1145/2213977.2213991 | 200 | 5372 | `4a2a08eae9ba` | D2 元数据核验 |
| D10b | https://api.crossref.org/works?query.bibliographic=Comparison+of+Threshold+Stop+Rules+and+Maximum+for+Independent+Nonnegative+Random+Variables+Samuel-Cahn&rows=3 | 200 | 16262 | `4010152ec778` | Samuel–Cahn 元数据 |
| D9b | https://api.openalex.org/works?search=Comparison+of+Threshold+Stop+Rules+and+Maximum+for+Independent+Nonnegative+Random+Variables&per-page=3 | 200 | 58764 | `fa80fe61e2cf` | Samuel–Cahn 检索元数据 |
| D19 | https://projecteuclid.org/journals/annals-of-probability/volume-12/issue-4/Comparison-of-Threshold-Stop-Rules-and-Maximum-for-Independent-Nonnegative/10.1214/aop/1176993150.pdf | 200 | 1157 | `78d55f94ea1c` | 反爬页（弃用） |
| T17 | https://api.crossref.org/works/10.4135/9781529693140 | 200 | 1334 | `5ce5fac31f3b` | 元数据核对（未核心） |

### 2.2 GitHub Search 实拉（13 查询 / 14 次，GD1 首次 403 重试 200；13 个查询全部 200 成功）

| ID | 查询 | HTTP | Bytes | SHA1 前12 | 总数 | Top 代表仓 |
|---|---|---:|---:|---|---:|---|
| GT1 | Balke Pearl bounds | 200 | 38771 | `1bab40aeebaa` | 7 | remlapmot/bpbounds-stata ★1 Balke-Pearl nonparametric bounds for the average causal effect impl |
| GT2 | partial identification treatment effects | 200 | 17105 | `aa34eb023a7e` | 3 | rgklab/partial_identification ★6 Partial Identification of Treatment Effects with Implicit Gene |
| GT3 | Manski bounds | 200 | 53146 | `44903af0d452` | 9 | vyasenov/manski-nonparametric-bounds ★0 Estimate various non-parametric bounds for treatment ef |
| GT4 | causal bounds instrumental variable | 200 | 19235 | `af64247b41c3` | 3 | bhanupriyamaddali/causal-inference-engine ★1 Causal effect estimation library implementing DiD, |
| GD1 | prophet inequality | 403 | 280 | `82b7f9c2f629` |  |  |
| GD2 | prophet secretary | 200 | 58619 | `cde8fcc9e06e` | 17 | lemmarc/prophet-secretary ★1 Computer-assisted proofs of upper and lower bounds for the single- |
| GD3 | online selection prophet | 200 | 5900 | `49b4418de31c` | 1 | ahqspxy/order-selection-green-kernel ★0 Online supplement to "Order-selection Prophet Inequalit |
| GD4 | prophet inequality algorithm | 200 | 10623 | `e0bb4c8f214e` | 2 | Luca-vdB/prophet-inequality-jax ★0 This repository contains jax implementations of algorithms t |
| GE1 | deterministic simulation testing | 200 | 91479 | `cf79fed439bf` | 561 | anomalyco/tear ★2311 Deterministic simulation and model-based testing. Verify your code.; duane |
| GE2 | FoundationDB simulation | 200 | 51505 | `4e4c6d48bc89` | 9 | thoughtpolice/foundationdb-k8s ★5 Experiments with FoundationDB Simulation on Kubernetes; arniw |
| GE3 | madsim | 200 | 53631 | `fe4d23b37730` | 33 | madsim-rs/madsim ★1204 Magical Deterministic Simulator for distributed systems in Rust.; madsim |
| GE4 | turmoil simulation | 200 | 37384 | `4bddbba194f4` | 6 | s2-streamstore/mad-turmoil ★57 madsim-inspired determinism for turmoil-based simulation tests;  |
| GE5 | VOPR TigerBeetle | 200 | 17347 | `84a944eb0f11` | 3 | xiaoyyy5221319135/tigerbeetle-vopr-io-14625 ★0 ; Campbelljennifer769/tigerbeetle-vopr-sim-check |

- GD1 首次 403（280B，`82b7f9c2f629`）；重试 JSON `gh_GD1_retry.json` 200、total_count=28、Top 含 `MehranTaghian/prophet-inequlity-implementation` / `shea256/matroid-prophet-inequality` / `Koooki3/oblivious-ocrs`；不重复计入 13 条查询。

### 2.3 GitHub 同类仓库页/README 实拉（26 条；25×200 + 1×404）

| ID | 类型 | 仓库 | URL | HTTP | Bytes | SHA1 前12 |
|---|---|---|---|---:|---:|---|
| REP_T1_repo | repo | remlapmot/bpbounds | https://github.com/remlapmot/bpbounds | 200 | 271547 | `3cd0a7c3ee33` |
| REP_T1_readme | readme | remlapmot/bpbounds | https://raw.githubusercontent.com/remlapmot/bpbounds/master/README.md | 200 | 2222 | `46708fa7dafd` |
| REP_T2_repo | repo | remlapmot/bpbounds-stata | https://github.com/remlapmot/bpbounds-stata | 200 | 220853 | `c6a74f6b0185` |
| REP_T2_readme | readme | remlapmot/bpbounds-stata | https://raw.githubusercontent.com/remlapmot/bpbounds-stata/master/README.md | 200 | 1662 | `39e3bd75f8fd` |
| REP_T3_repo | repo | rgklab/partial_identification | https://github.com/rgklab/partial_identification | 200 | 202332 | `f2e495a99ad8` |
| REP_T3_readme | readme | rgklab/partial_identification | https://raw.githubusercontent.com/rgklab/partial_identification/main/README.md | 200 | 101 | `28853f13dfc8` |
| REP_T4_repo | repo | vyasenov/manski-nonparametric-bounds | https://github.com/vyasenov/manski-nonparametric-bounds | 200 | 230874 | `1f4d4ed06d1a` |
| REP_T4_readme | readme | vyasenov/manski-nonparametric-bounds | https://raw.githubusercontent.com/vyasenov/manski-nonparametric-bounds/main/README.md | 200 | 730 | `4ed70312543f` |
| REP_D1_repo | repo | MehranTaghian/prophet-inequlity-implementation | https://github.com/MehranTaghian/prophet-inequlity-implementation | 200 | 214311 | `837e29bfa2a7` |
| REP_D1_readme | readme | MehranTaghian/prophet-inequlity-implementation | https://raw.githubusercontent.com/MehranTaghian/prophet-inequlity-implementation/master/README.md | 404 | 14 | `78fb38f212fa` |
| REP_D2_repo | repo | shea256/matroid-prophet-inequality | https://github.com/shea256/matroid-prophet-inequality | 200 | 276031 | `7fd64d92fac4` |
| REP_D2_readme | readme | shea256/matroid-prophet-inequality | https://raw.githubusercontent.com/shea256/matroid-prophet-inequality/master/README.md | 200 | 5785 | `1357e3cf90d0` |
| REP_D3_repo | repo | Luca-vdB/prophet-inequality-jax | https://github.com/Luca-vdB/prophet-inequality-jax | 200 | 234733 | `2f5030501b99` |
| REP_D3_readme | readme | Luca-vdB/prophet-inequality-jax | https://raw.githubusercontent.com/Luca-vdB/prophet-inequality-jax/main/README.md | 200 | 5430 | `da17e49d8bea` |
| REP_D4_repo | repo | lemmarc/prophet-secretary | https://github.com/lemmarc/prophet-secretary | 200 | 259329 | `1b502971b750` |
| REP_D4_readme | readme | lemmarc/prophet-secretary | https://raw.githubusercontent.com/lemmarc/prophet-secretary/main/README.md | 200 | 4033 | `30a9fbb87c49` |
| REP_E1_repo | repo | ivanyu/awesome-deterministic-simulation-testing | https://github.com/ivanyu/awesome-deterministic-simulation-testing | 200 | 258574 | `86a2f3a70d9c` |
| REP_E1_readme | readme | ivanyu/awesome-deterministic-simulation-testing | https://raw.githubusercontent.com/ivanyu/awesome-deterministic-simulation-testing/main/README.md | 200 | 5572 | `e9ca78977085` |
| REP_E2_repo | repo | parag-labs/deterministic-sim-testing | https://github.com/parag-labs/deterministic-sim-testing | 200 | 287080 | `3d0c5bd03184` |
| REP_E2_readme | readme | parag-labs/deterministic-sim-testing | https://raw.githubusercontent.com/parag-labs/deterministic-sim-testing/main/README.md | 200 | 6264 | `e638819fb005` |
| REP_E3_repo | repo | s2-streamstore/mad-turmoil | https://github.com/s2-streamstore/mad-turmoil | 200 | 234048 | `3a002d4ee813` |
| REP_E3_readme | readme | s2-streamstore/mad-turmoil | https://raw.githubusercontent.com/s2-streamstore/mad-turmoil/main/README.md | 200 | 1760 | `7f0d29b4b628` |
| REP_E4_repo | repo | anomalyco/tear | https://github.com/anomalyco/tear | 200 | 316245 | `4ea4521a4d6c` |
| REP_E4_readme | readme | anomalyco/tear | https://raw.githubusercontent.com/anomalyco/tear/dev/README.md | 200 | 10358 | `a3ea399dff7f` |
| REP_E5_repo | repo | madsim-rs/MadRaft | https://github.com/madsim-rs/MadRaft | 200 | 227750 | `2211e79b9294` |
| REP_E5_readme | readme | madsim-rs/MadRaft | https://raw.githubusercontent.com/madsim-rs/MadRaft/main/README.md | 200 | 2803 | `10487c4c5201` |

## 三、深挖来源与证据

### TI · Balke–Pearl 部分识别边界

- **T2（Balke & Pearl 1997, JASA 92(439):1171–1176，DOI `10.1080/01621459.1997.10474074`）**：随机分配 Z + 排他限制、不要求单调性；16 个响应类型写成线性规划，ACE 界为 8 个仿射式 max（下界）/min（上界）的闭式解；界宽不超过非依从率 `P(D=1|Z=0)+P(D=0|Z=1)`，即使多达 50% 换组也可缩为点；精确识别条件=两臂依从率相同且至少一个治疗臂中 (Y,Z) 完全相关；instrumental inequality 只用观测分布检验（式 6，单调性下式 7）；§5 指出 ITT 与 IV 都可能落在理论界之外，complier 依从依赖激励不可外推。
- **T2 实证**：北苏门答腊维生素 A 试验（450 村，221 对照/229 治疗）：ITT `+0.0026`、IV `0.0035`，ACE 识别界 `[−0.1946, 0.0054]`（最多增死亡风险 19.46%、最多少 0.54%）；LRC-CPPT 337 例、治疗组 60.6% 未按方案达剂量，ITT `0.408`、ACE 界 `[0.262, 0.868]`（至少 +26.2%）。
- **T3（Swanson 综述，PMC6752717）**：Oregon Medicaid ED 任一就诊，无约束 Manski 界为单位全长；加 IV 后 natural 与 Balke–Pearl 界相同 `[−0.287, 0.452]`（该数据还发现 ≥1.3% defiers 时效应方向不再识别）。
- **T8（Lordan & Nobari 2025，arXiv:2509.01622v1）**：经典 Manski 界依赖样本极值，重尾企业数据下覆盖不足/界无界；`concATE` 用 DKW 尾界+delta-method 方差+Bonferroni（群序贯版控 FWER）；945 家上市公司 2015Q2–2022Q1，增长行业≈30%/周期行业≈65% 高管性别多样性门槛。

### DI · Prophet Inequality 先知不等式

- **D1（Kira Goldner DS 574 L11）**：标准模型、两条 1/2 阈值规则（`T=½E[max]` 与中位阈值 `P(max≤T)=½`）、证明直觉与紧例（X1≡1、X2=1/ε 以 ε 概率→在线≤1 先知→2）。
- **D15（Paul Dütting 暑期学校 Part 1）**：i.i.d. 0.745（Hill–Kertz 1982 / Correa et al. 2017 最优）；Prophet Secretary 的 OPT/ALG 表：算法下界 1/1.495≈0.669，不可能性上界 1.366→1.3785（竞争比上界 0.732→0.7254）；单样本单物品紧 2-近似；i.i.d. o(n) 样本下界 1/e。
- **D2（Kleinberg & Weinberg STOC 2012，arXiv:1201.04764）**：单 matroid 1/2 竞争；p 个 matroid 交时 OPT/ALG ≤ O(p)，且该量级紧。
- **D5（Brüstle–Cohen–Leonardi，arXiv:2602.17358v1）**：保守预测 `M(X)≥ṽ≥αM(X)`；α-oblivious 策略 α=0 保 1/2、α=1 达 3/4；同时 α=1>3/4 且 α=0=1/2 不可能；α 已知时最优 `1/(2−α)`。
- **D7（Feng–Jin–Wu–Xiang，arXiv:2610.24711v1）**：仅知 n 与 `E[max]`；固定顺序 1/2 最优、i.i.d. 0.7419、prophet secretary 0.6902。
- **D6（Navneel Singhal，arXiv:2612.26657v1，*The sharp prophet secretary inequality*）**：给出 `c=0.7226353826795860626343151148`（28 位）并与 companion paper 合成 sharp 常数。

### EI · Deterministic Simulation Testing 确定性仿真测试

- **E3（FDB Testing 官方文档）**：整集群模拟在单线程进程；确定性=完全可重复；真实:模拟时间通常约 10:1；夜间数万次模拟、累计约 1 万亿 CPU 时等效；BUGGIFY；`UNIT_TEST_SEED` 默认 1、0=随机、失败打印 seed；swizzle-clogging 故障模式。
- **E25（FDB SIGMOD 2023 论文 §4）**：Flow 单线程确定性执行；fail-stop/重启/网络分区/延迟/未 sync 写入损坏；swarm testing；条件覆盖宏；局限=性能不可靠、第三方/非 Flow 代码不可测、OS/FS 语义差异。
- **E5（BUGGIFY 专文）**：编译进生产二进制但仅 simulation 为真；每使用点首次求值整轮一次掷骰（非每次调用重掷）；默认 25%，`BUGGIFY_WITH_PROB` 可调。
- **E2（TigerBeetle VOPR 博客）**：受 Dropbox Nucleus/DST 启发；单进程跑副本+客户端、全部 I/O mock（网络模拟器+内存存储模拟器）；按 seed 控故障种类/程度；验线性一致性；3.3s≈39min、1h≈1month、1d≈2years、10 模拟器 24/7。
- **E6/E7（Antithesis）**：单核确定性 hypervisor，虚拟时间/网络/磁盘+故障注入，可 100% 重放；E7 PMC `instructions retired` 约每 `10^12` 条误计 1 条；E6 限制：空状态启动、非 sound/不完备、内核模块/外部依赖/裸机受限、是测试非形式化验证。
- **E10/E12/E14（Rust 生态）**：madsim 确定性 runtime 单机模拟网络/时间/IO；turmoil 是 Tokio 单线程离散事件模拟器；shuttle 是随机并发调度器（pass≠证明）。
- **E20/E21（产业实践）**：Cockroach Labs 借助 Antithesis 找到并近乎确定复现“百万分之一” CockroachDB bug；Stripe Testing 2.0 五步=确定性执行→自动生成测试→敌对故障注入→系统/代码性质断言→100% 重放。

## 四、本轮独点（3 模块 × 各 1 条，双键均 0 命中）

1. **TI · r1653A · Balke–Pearl 部分识别边界**：随机分配 Z+非依从下，ITT 与 IV/LATE 均不是全体 ACE；只靠随机化+排他限制，把 16 响应类型写成 LP，得 ACE 的 8 仿射式 max/min 闭式尖锐界（不必单调性），界宽 ≤ 非依从率且最多 50% 换组也可缩为点；T2 实证维生素 A `[−0.1946,0.0054]` 与 LRC-CPPT `[0.262,0.868]`；T8 指有限样本需 concATE 修正。判据=先定 estimand→验随机化/排他限制/单调性→算非依从率与 p(y,d|z)→同报 Manski 基线+Balke–Pearl 界→按最坏端解释并另报抽样 CI；反模式=把 ITT/LATE 当全体 ACE、把界中点当点估计、隐界宽、默认单调性。提升层=可复用 Skill+工作流；触发词=Balke–Pearl bounds、partial identification、部分识别、sharp bounds、noncompliance、ACE bounds、instrumental inequality、Manski bounds、exclusion restriction。落地 `meta/ti-critical-reasoning` v2.30.0（`references/r1653A_BalkePearl部分识别边界.md`）。
2. **DI · r1653B · Prophet Inequality 先知不等式**：独立非负 Xi、分布已知、固定顺序、单次不可回退，基准 OPT=E[max]；阈值 `T=½OPT` 或中位阈值达 1/2 且紧（X1≡1、X2=1/ε）；i.i.d. 0.745、prophet secretary sharp 0.722635（Singhal 2026）、matroid 1/2 且 p 交 OPT/ALG≤O(p)、mean-only 0.7419/0.6902、保守预测 1/2→3/4。判据=判单次/不可回退/分布/顺序→写 OPT→无预测用 T=½OPT 或中位阈值→i.i.d./随机顺序/预测/均值-only 换对应常数→报 E[ALG]/OPT 与最坏例；反模式=把期望 1/2 当每次保证、按 E[Xi] 排序、1/2 套相关/多选、与 §r1537A 秘书问题/§r1647B Pandora 混用。提升层=可复用 Skill+工作流；触发词=prophet inequality、先知不等式、prophet secretary、threshold algorithm、1/2 competitive、E[max]、matroid prophet、mean-only prophet。落地 `meta/di-decision-tradeoff` v1.61.0（`references/r1653B_先知不等式ProphetInequality.md`）。
3. **EI · r1653C · Deterministic Simulation Testing**：单线程种子化模拟器收编时钟/调度/网络/磁盘/RNG，同 seed 同 trace 可重放；FDB 从首版前按确定性写库，单进程整集群，真实:模拟≈10:1、夜间数万次/约 1 万亿 CPU 时、BUGGIFY 每使用点整轮一次/默认 25%/生产二进制恒假；VOPR 单进程 mock IO+线性一致性（3.3s≈39min、1h≈1月、1d≈2年、10 实例 24/7）；Antithesis 单核 hypervisor 虚拟时间+100% 重放但非 sound；madsim/turmoil 局部确定、shuttle 随机调度。判据=列全非确定性源与 seam→选自研 runtime 或超管理程序→CI 记 seed+commit+workload/故障配置→底层+高层故障注入→oracle→失败 seed 进回归；反模式=把百万次通过当证明、漏 mock 真实时钟/线程、seed 不落盘、以 DST 替代真实压测。提升层=工作流+可复用 Skill；触发词=deterministic simulation testing、DST、确定性仿真测试、FoundationDB、BUGGIFY、TigerBeetle、VOPR、Antithesis、madsim、turmoil、shuttle、seed replay。落地 `engineering/ei-reliability` v4.0.0（`references/r1653C_确定性仿真测试DeterministicSimulationTesting.md`）。

## 五、收尾机检（commit 前）

| 检查 | 命令 | 退出码 | 结果 |
|---|---|---:|---|
| 技能缺口审计 | `python3 _tools/skill_gap_audit.py` | 0 | 126 个 SKILL.md；硬缺口 0 / 软告警 0；frontmatter/name/description/本地引用/重复标题/KB 同步通过 |
| 十三模块分类 | `python3 _tools/module_classify.py --check` | 0 | 十三模块主标签 126 个 / 全库 126 个 SKILL.md |
| 技能索引 | `python3 _tools/verify_skill_index.py` | 0 | 126 技能；§3/§4/附录C 三表 missing=0 phantom=0 版本不符=0；8 类归档/description/旧路径全通过 |
| 两层索引审计（staged） | `python3 _tools/two_layer_audit.py --staged` | 0 | 扫描 7170 个 md · 已拆自洽 2 个 · HARD 0 · WARN 0 |
| 空白错误检查 | `git diff --cached --check` | 0 | 通过 |

- 新条目版本：`meta/ti-critical-reasoning` 2.29.0→**2.30.0**；`meta/di-decision-tradeoff` 1.60.0→**1.61.0**；`engineering/ei-reliability` 3.99.0→**4.0.0**。
- SKILL.md 行数：TI **500**（加 5 行路由、删 5 空行）；DI **372**（加 5 行路由）；EI **500**（加 5 行路由、删 5 空行）。
- 写前双键均 0 命中（见 §一）；写后仅本轮新增内容含这些键。
- 精确暂存：仅 `git add` 本轮文件；commit 使用 `user.name=doubao`、`user.email=doubao@local`，message `learn(r1653): BalkePearl与先知不等式与确定性仿真测试 3独点`。
- 推送：`GIT_TERMINAL_PROMPT=0 git push origin main` 只试 1 次；失败即停、不重试、不强推，`r1653.patch` 与 `r1653_record.md` 待本机实例/WB 并入。

