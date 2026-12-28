# r1663 交接记录（2026-12-28，豆包，PDI / TI / DI）

- 轮号：r1663（上一轮 r1662，`551fdb8`）
- Commit：`8f68cdc6829ba4ac25743b5a9e22b1c3f946364c`（short `8f68cdc`）
- 提交者：doubao <doubao@local>
- 提交时间：2026-12-28 00:55:04 +0800
- 提交信息：`learn(r1663): 预测决策规则错配与GCLMAD与澄清动态厌烦 3独点`
- 改动统计：17 files changed, 349 insertions(+), 23 deletions(-)（13 改 + 4 新）
- 写入基线：HEAD `551fdb8`；`origin/main` `186a788`；`HEAD...origin/main` = 35 ahead / 8 behind
- 推送状态：单次 `GIT_TERMINAL_PROMPT=0 git push` → exit 128（无 GitHub 写凭证）；未重试、未强推；**待本机实例/WB 并入**
- Patch：`r1663.patch`（104,814 B；`git apply --check --reverse` exit 0）
- 留痕文件：`memory/co-learn/doubao/2026-12-28/2026-12-28_学习轮r1663_三轮实拉_PDI_TI_DI_预测决策规则错配与GCLMAD与澄清动态厌烦.md`

## 一、改动文件清单（git diff-tree --name-status）

```
M	"00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
M	"00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
M	"_toc/\345\217\230\346\233\264\350\256\260\345\275\225/2026-12_p5.md"
A	"memory/co-learn/doubao/2026-12-28/2026-12-28_\345\255\246\344\271\240\350\275\256r1663_\344\270\211\350\275\256\345\256\236\346\213\211_PDI_TI_DI_\351\242\204\346\265\213\345\206\263\347\255\226\350\247\204\345\210\231\351\224\231\351\205\215\344\270\216GCLMAD\344\270\216\346\276\204\346\270\205\345\212\250\346\200\201\345\216\214\347\203\246.md"
M	meta/di-decision-tradeoff/SKILL.md
M	meta/di-decision-tradeoff/references/knowledge-base.md
A	"meta/di-decision-tradeoff/references/r1663C_\346\276\204\346\270\205\346\217\220\351\227\256\345\212\250\346\200\201\345\216\214\347\203\246\344\270\216\351\224\201\345\256\232.md"
M	meta/pdi-forecasting/SKILL.md
M	meta/pdi-forecasting/references/knowledge-base.md
A	"meta/pdi-forecasting/references/r1663A_\351\242\204\346\265\213\345\206\263\347\255\226\350\247\204\345\210\231\351\224\231\351\205\215PreferenceAlignment.md"
M	meta/ti-critical-reasoning/SKILL.md
M	meta/ti-critical-reasoning/references/knowledge-base.md
A	"meta/ti-critical-reasoning/references/r1663B_GCLMAD\350\256\244\347\237\245\345\206\262\347\252\201\345\233\276\345\256\232\344\275\215.md"
M	"module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
M	module-memory/DI/MEMORY.md
M	module-memory/PDI/MEMORY.md
M	module-memory/TI/MEMORY.md
```

## 二、提交统计

```
...270\211\346\226\271\347\272\252\345\276\213.md" |   6 +-
 ...1\200\346\234\211AI\345\205\245\345\217\243.md" |   8 +-
 .../2026-12_p5.md"                                 |   8 ++
 ...212\250\346\200\201\345\216\214\347\203\246.md" | 148 +++++++++++++++++++++
 meta/di-decision-tradeoff/SKILL.md                 |   7 +-
 .../references/knowledge-base.md                   |   2 +
 ...203\246\344\270\216\351\224\201\345\256\232.md" |  51 +++++++
 meta/pdi-forecasting/SKILL.md                      |  12 +-
 meta/pdi-forecasting/references/knowledge-base.md  |   2 +
 ...\351\224\231\351\205\215PreferenceAlignment.md" |  49 +++++++
 meta/ti-critical-reasoning/SKILL.md                |  12 +-
 .../references/knowledge-base.md                   |   2 +
 ...252\201\345\233\276\345\256\232\344\275\215.md" |  50 +++++++
 ...210\206\347\261\273\346\200\273\350\241\250.md" |   6 +-
 module-memory/DI/MEMORY.md                         |   3 +
 module-memory/PDI/MEMORY.md                        |   3 +
 module-memory/TI/MEMORY.md                         |   3 +
 17 files changed, 349 insertions(+), 23 deletions(-)
```

## 三、三项机检与暂存区审计

### skill_gap_audit.py（exit 0）

```
技能缺口审计 · 126 个 SKILL.md
硬缺口 0 · 软告警 0

通过：frontmatter / name / description / 本地引用 / 重复标题 / KB 同步

```

### module_classify.py --check（exit 0）

```
[OK  ] 十三模块分类一致：13 模块主标签 126 个 / 全库 126 个 SKILL.md

```

### verify_skill_index.py（exit 0）

```
======================================================================
技能仓库索引对账 · 真身：/home/user/Doubao/chats/auto-learn/AI-Skills
======================================================================
磁盘实际技能数：126
  §3 分类表         解析到 126 条
  §4 技能清单        解析到 126 条
  附录C 版本表        解析到 126 条

--- ① 集合一致 / ② 版本准确 ---
[OK  ] §3 分类表       missing=0 phantom=0 版本不符=0
[OK  ] §4 技能清单      missing=0 phantom=0 版本不符=0
[OK  ] 附录C 版本表      missing=0 phantom=0 版本不符=0

--- ③ 三表互账 ---
[OK  ] §3 vs §4 差异=0
[OK  ] §4 vs 附录C 差异=0

--- ④ 8 类归档（根目录禁平铺） ---
根目录平铺=0，8 类之外游离=0 
[OK  ] 全部技能均落在 8 类目录内

--- ⑤ description 非空门禁 ---
缺少非空 description 的技能：0 
[OK  ] 全部技能均可被正确触发

--- ⑥ 旧路径扫描（规则自述句除外） ---
真实违规行：0 
[OK  ] 未发现真实旧路径引用

======================================================================
全部通过：三表实时同步 · 版本准确 · 8类归档 · description 非空 · 无旧路径
======================================================================

```

### 暂存区附加

- `git diff --cached --check` → exit 0
- `python3 _tools/two_layer_audit.py --staged` → exit 0：扫描 7,201 个 md · 已拆自洽 2 个 · HARD 0 · WARN 0
- 精确暂存 17 文件（13 改 + 4 新），无 `git add -A`

## 四、推送日志（单次，exit 128）

```
fatal: could not read Username for 'https://github.com': terminal prompts disabled
push_exit:128
```

## 五、留痕全文

# 2026-12-28 学习轮 r1663 三轮实拉（PDI / TI / DI）：预测决策规则错配 · GCL-MAD 认知冲突图 · 澄清提问动态厌烦成本

- 触发：TaskID 19235033904642 定时任务；用户原话「现在试试 然后把自动学习任务启动」——换号继承后恢复豆包侧自动学习，接续云端 r 系列。
- 写前基线：本地 HEAD `551fdb8`（r1662，PI/SI/AI）；分支 `main`；受控 md **7,837** 个（写前）；`git pull --ff-only` 后 `origin/main` 为 `186a788`，因本地分叉失败（`HEAD...origin/main` = 34 ahead / 8 behind），未 reset、未 merge、不改他人产物，本轮基于本地 HEAD 续跑。写前工作树干净。
- 轮号：最新留痕 r1662 → 本轮 **r1663**。轮转：固定序列 TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI（KI 论文域排除）；上一 13 模块轮 r1662 已用 PI/SI/AI，顺延取 **PDI / TI / DI**。
- 预读：`00_做前预读_共学三方纪律.md`、`memory/co-learn/doubao/00_做前预读_指针.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_换号继承_先读我.md`；另读 `00_技能话语与分类规范.md`、r1662 留痕、r1658 留痕（同 PDI/TI/DI 上一轮）、r1661 留痕与三模块记忆。近 3 日留痕：豆包 73 / 29 / 32、workbuddy 0 / 10 / 0；未检索到新的「不落地判非清单」。
- 实拉汇总：网页/PDF **15 条（200×15）**（含弃选候选 CAVEAT/SteerGen/CP 的 abs/html 6 条；最终 PDI/TI/DI 各 abs/html/pdf 3 条）；GitHub 仓库页/README **18 条（200×18，9 仓）**；GitHub Search **20 次（200×16 + 403×4 次级限流，未反复重试）**；arXiv API 查询 10 个关键词 + 1 个批量摘要（11 个 XML 均 200）。证据 `r1663_sources/`。

## 一、信源实拉表（网页/PDF）

| ID | URL | HTTP | Bytes | SHA1_12 | Note |
|---|---|---|---|---|---|
| PDI_abs | https://arxiv.org/abs/2612.22554v1 | 200 | 40632 | 3f735df840a4 | 选定 PDI（Preference Alignment for Probabilistic Forecasts） |
| PDI_html | https://arxiv.org/html/2612.22554v1 | 200 | 629306 | bfc75ad3d728 | 选定 PDI（Preference Alignment for Probabilistic Forecasts） |
| PDI_pdf | https://arxiv.org/pdf/2612.22554v1 | 200 | 776321 | 58170c0a28aa | 选定 PDI（Preference Alignment for Probabilistic Forecasts） |
| TI_abs | https://arxiv.org/abs/2612.41017v1 | 200 | 42625 | 1affea838948 | 选定 TI（GCL-MAD） |
| TI_html | https://arxiv.org/html/2612.41017v1 | 200 | 418566 | be45e2d2de75 | 选定 TI（GCL-MAD） |
| TI_pdf | https://arxiv.org/pdf/2612.41017v1 | 200 | 1902707 | d2969f5f44a6 | 选定 TI（GCL-MAD） |
| DI_abs | https://arxiv.org/abs/2612.26901v1 | 200 | 46182 | 2956eea16381 | 选定 DI（The Price of Asking Again） |
| DI_html | https://arxiv.org/html/2612.26901v1 | 200 | 997515 | f1ebd5bbfbc7 | 选定 DI（The Price of Asking Again） |
| DI_pdf | https://arxiv.org/pdf/2612.26901v1 | 200 | 651139 | 7b515b869d95 | 选定 DI（The Price of Asking Again） |
| DISC_CAVEAT_abs | https://arxiv.org/abs/2612.32544v1 | 200 | 44200 | c2e5aa81142f | 弃选候选（CAVEAT，TI/DI 备选） |
| DISC_CAVEAT_html | https://arxiv.org/html/2612.32544v1 | 200 | 1199413 | 7cf370b5efbf | 弃选候选（CAVEAT，TI/DI 备选） |
| DISC_STEER_abs | https://arxiv.org/abs/2612.39241v1 | 200 | 43764 | 2215c47ba239 | 弃选候选（SteerGen，DI 备选） |
| DISC_STEER_html | https://arxiv.org/html/2612.39241v1 | 200 | 1453942 | 8fde8ea823e5 | 弃选候选（SteerGen，DI 备选） |
| DISC_CP_abs | https://arxiv.org/abs/2612.15806v1 | 200 | 42633 | 05ac67cd4fda | 弃选候选（Instance-Dependent Conformal Prediction，PDI 备选） |
| DISC_CP_html | https://arxiv.org/html/2612.15806v1 | 200 | 167122 | 897293612be8 | 弃选候选（Instance-Dependent Conformal Prediction，PDI 备选） |

## 二、GitHub Search API 检索表

| ID | Query | HTTP | Bytes | SHA1_12 | Total |
|---|---|---|---|---|---|
| S_PDI_title | "Preference Alignment for Probabilistic Forecasts" | 200 | 55 | 119407a3b745 | 0 |
| S_PDI_shape | SHAPE probabilistic forecast preference alignment | 200 | 5166 | d3148b969118 | 1 |
| S_PDI_decision | decision-focused probabilistic forecasting quantile newsvendor | 403 | 280 | f618c6963faf | — |
| S_PDI_aci | adaptive conformal inference forecasting time series | 200 | 6440 | e66202931fc1 | 1 |
| S_TI_caveat | CAVEAT hypothesis-space inadequacy | 200 | 55 | 119407a3b745 | 0 |
| S_TI_gcl | GCL-MAD conflict localization multi-agent debate | 403 | 280 | f618c6963faf | — |
| S_TI_mad | epistemic conflict graph LLM debate | 200 | 55 | 119407a3b745 | 0 |
| S_TI_inadequacy | calibrated verification triage hypothesis space | 200 | 55 | 119407a3b745 | 0 |
| S_DI_clarify | optimal clarification AI assistant annoyance | 200 | 55 | 119407a3b745 | 0 |
| S_DI_voi | clarification value of information LLM agent | 200 | 44180 | 4564f849a990 | 1 |
| S_DI_steer | SteerGen temporal policy LLM agent | 403 | 280 | f618c6963faf | — |
| S_MISC_quantile | probabilistic forecasting decision rule quantile calibration | 200 | 55 | 119407a3b745 | 0 |
| S_TI_gcl_exact | GCL-MAD multi-agent debate | 200 | 55 | 119407a3b745 | 0 |
| S_TI_caveat2 | hypothesis-space inadequacy causal diagnosis verification | 200 | 55 | 119407a3b745 | 0 |
| S_DI_clarify2 | clarification questions LLM value of information | 200 | 44180 | 4564f849a990 | 1 |
| S_DI_ask | ask or assume clarifying question user annoyance | 200 | 55 | 119407a3b745 | 0 |
| S_DI_steer2 | SteerGen temporal policy LLM agents | 403 | 279 | 87ca3fd1a3ed | — |
| S_TI_calibration | calibrated verification hypothesis space reasoning | 200 | 55 | 119407a3b745 | 0 |
| S_TI_mad_broad | multi-agent debate LLM reasoning | 200 | 46644 | 1fa3300b473f | 78 |
| S_DI_clarify_broad | clarifying questions LLM agent | 200 | 46695 | 2951bc21a442 | 24 |

说明：403×4 为 GitHub Search 次级限流（280/279 B），未反复重试；改走宽泛查询、仓库页与 README 实拉。精确标题/方法名查询 `Preference Alignment for Probabilistic Forecasts`、`GCL-MAD`、`epistemic conflict graph`、`Price of Asking Again` 均为 0 仓。

## 三、GitHub 同类仓库/README 实拉表

| ID | Kind | URL | HTTP | Bytes | SHA1_12 | Note |
|---|---|---|---|---|---|---|
| PDI_N1_page | PDI_N1 | https://github.com/ShawnYoung97/SHAPE | 200 | 241949 | 6c25871807c7 | PDI 邻近仓 `ShawnYoung97/SHAPE` |
| PDI_N1_readme | PDI_N1 | https://raw.githubusercontent.com/ShawnYoung97/SHAPE/HEAD/README.md | 200 | 2539 | 8d46af483e3e | PDI 邻近仓 `ShawnYoung97/SHAPE` |
| PDI_N2_page | PDI_N2 | https://github.com/yolish/moe_unc_tsf | 200 | 229697 | f703d3462052 | PDI 邻近仓 `yolish/moe_unc_tsf` |
| PDI_N2_readme | PDI_N2 | https://raw.githubusercontent.com/yolish/moe_unc_tsf/HEAD/README.md | 200 | 1323 | 55258d69c5fe | PDI 邻近仓 `yolish/moe_unc_tsf` |
| PDI_N3_page | PDI_N3 | https://github.com/danielwork12121-lab/conformal-forecast | 200 | 293610 | 1d6b240f0b58 | PDI 邻近仓 `danielwork12121-lab/conformal-forecast` |
| PDI_N3_readme | PDI_N3 | https://raw.githubusercontent.com/danielwork12121-lab/conformal-forecast/HEAD/README.md | 200 | 16991 | 688a9c50115f | PDI 邻近仓 `danielwork12121-lab/conformal-forecast` |
| TI_OFF_page | TI_OFF | https://github.com/asfhkgrfgd/GCL-MAD | 200 | 205220 | b4f0453c4ad8 | TI 官方代码仓 `asfhkgrfgd/GCL-MAD` |
| TI_OFF_readme | TI_OFF | https://raw.githubusercontent.com/asfhkgrfgd/GCL-MAD/HEAD/README.md | 200 | 1432 | c6069f742101 | TI 官方代码仓 `asfhkgrfgd/GCL-MAD` |
| TI_N1_page | TI_N1 | https://github.com/tmlr-group/ECON | 200 | 337341 | 0e7044f98262 | TI 邻近仓 `tmlr-group/ECON` |
| TI_N1_readme | TI_N1 | https://raw.githubusercontent.com/tmlr-group/ECON/HEAD/README.md | 200 | 13810 | 79e9eb27c628 | TI 邻近仓 `tmlr-group/ECON` |
| TI_N2_page | TI_N2 | https://github.com/lkaesberg/decision-protocols | 200 | 239751 | 6e7f4085b8a7 | TI 邻近仓 `lkaesberg/decision-protocols` |
| TI_N2_readme | TI_N2 | https://raw.githubusercontent.com/lkaesberg/decision-protocols/HEAD/README.md | 200 | 3818 | 59bf121f1ee2 | TI 邻近仓 `lkaesberg/decision-protocols` |
| DI_N1_page | DI_N1 | https://github.com/LhyJason/elicitor | 200 | 296096 | 22a3f3c709db | DI 邻近仓 `LhyJason/elicitor` |
| DI_N1_readme | DI_N1 | https://raw.githubusercontent.com/LhyJason/elicitor/HEAD/README.md | 200 | 12400 | d42d9127de72 | DI 邻近仓 `LhyJason/elicitor` |
| DI_N2_page | DI_N2 | https://github.com/anetrebskii/tuplet | 200 | 309013 | 4a3fe7c3a7f7 | DI 邻近仓 `anetrebskii/tuplet` |
| DI_N2_readme | DI_N2 | https://raw.githubusercontent.com/anetrebskii/tuplet/HEAD/README.md | 200 | 10771 | c85a66c89a78 | DI 邻近仓 `anetrebskii/tuplet` |
| DI_N3_page | DI_N3 | https://github.com/youyou354/deterministic-agent-kit | 200 | 313015 | a85d0087efe8 | DI 邻近仓 `youyou354/deterministic-agent-kit` |
| DI_N3_readme | DI_N3 | https://raw.githubusercontent.com/youyou354/deterministic-agent-kit/HEAD/README.md | 200 | 20439 | 604528da5ca3 | DI 邻近仓 `youyou354/deterministic-agent-kit` |

说明：PDI 3 仓（SHAPE 官方偏好对齐概率预测；MoGU 不确定性门控时序；Conformal-Forecast 校准区间）；TI 3 仓（官方 GCL-MAD；ECON 辩论到贝叶斯 Nash 均衡；decision-protocols 投票/共识决策协议）；DI 3 仓（Elicitor 期望信息增益澄清；tuplet 澄清/规划/执行；deterministic-agent-kit 规则决策先补缺再问）。全部 page+README 双拉均 200。另尝试 GCL-MAD `PIPELINE.md` 一次 404，未计入本表。

## 四、深挖来源与关键事实

### r1663A（PDI）预测决策规则错配：固定读数只买中位数，先算价格再对齐消费标签

- 来源：João Sousa, Roberto Henriques，*Preference Alignment for Probabilistic Forecasts: The Decision Rule Matters More Than the Objective*，arXiv:2612.22554v1（2026-12-14，stat.ML/cs.LG；PDI_abs 40,632 B `3f735df840a4`；PDI_html 629,306 B `bfc75ad3d728`；PDI_pdf 776,321 B `58170c0a28aa`）。
- 决策规则：报 7 档分位；newsvendor 成本 `c(a,y)=c_u(y−a)^+ + c_o(a−y)^+`，临界比 `τ*=c_u/(c_u+c_o)`；自适应消费者读 `Q̂(τ*)`，固定读数读 `Q̂(τ0)`（通常中位数 1/2）。完美预测下固定读数 regret=`(c_u+c_o)·D(τ*,r0)`，D 是 `G(τ)=∫₀^τ Q(u)du` 的 Bregman 散度；高斯时固定/自适应成本比 `φ(0)/φ(z*)`，`τ*=.75/.833/.909` 对应 1.26×/1.60×/2.44×。
- 部署前价格：已校准预测可直接算 `Price(τ0)=(c_u+c_o)∫_{τ0}^{τ*}(Q(u)−Q(τ0))du`；平均 ECE 不是决策消费者摘要（与固定成本相关 −0.94~+0.14）；`|τ*−中位数覆盖|` 与成本 Spearman ρ=.83–.98。
- 实验：5 数据集（Energy α=10 τ*=.909；Retail α=3 .75；ETTh1/ETTh2 α=5 .833；Electricity α=10 .909），5 种子，context=100/horizon=24，3-way 时间切分，所有超参只在验证集选。
- 固定中位数价格：43% Energy、51% Electricity、41% ETTh2、7% Retail（Table 1）；生产端 τ*-pinball、验证集选权 blend、ACI 找回 96–110%（ETTh2 blend 失败仅 46%）；漂移 ETTh1 上 ACI 最好。
- 训练靶：多分位 fine-tune 只找回 34–46%（中位数头仅 0.2–1.2% 权重），median-targeted fine-tune 找回 96–102%；DPO 与直接形式只差几百分点（均值权 .89–1.05），目标选择是一阶。
- 放置精度：验证集预测价格高估 12–28%；holdout Energy 因中位覆盖漂到 .54 误差 54%；价格占成本≥10% 时预测/实测 0.73–1.28×；Chronos-T5-small 固定中位数价格 38–40%（ETTh1/ETTh2/Electricity）、22% Energy、2% Retail。
- 多周期：提前期 L∈{0,3,7} 的 backlogging 下 ETTh2/Electricity 价格 38–56%；lost sales 且 L≥3 时 τ* 分位不再是正确订货量（可多付至 80%），需消费者自调读数。
- GitHub 同类：`ShawnYoung97/SHAPE`（ICDM 2026 偏好对齐概率预测官方仓）、`yolish/moe_unc_tsf`（MoGU 不确定性门控）、`danielwork12121-lab/conformal-forecast`（EnbPI/time-series conformal）；精确标题检索 0 仓（作者称代码随出版公开）。

### r1663B（TI）GCL-MAD：把辩论从完整轨迹改为认知组件冲突图，只验证高置信冲突边

- 来源：Qiqi Wan, Jingyun Zhang, Hao Peng, Li Sun, Zhenhao Huang, Na Han, Cunli Mao, Min He, Hui Lin，*GCL-MAD: Graph-Guided Conflict Localization for LLM Multi-Agent Debate*，arXiv:2612.41017v1（2026-12-24，cs.AI；ICLR 2027；TI_abs 42,625 B `1affea838948`；TI_html 418,566 B `be45e2d2de75`；TI_pdf 1,902,707 B `d2969f5f44a6`）。
- 协议：Solver/Skeptical/Edge-case 三角色只产出结构化字段；每个字段归一为类型化节点 `v_i=(t_i,s_i)`（answer/reasoning-step/assumption/uncertainty/boundary-condition）；图构建器只写类型兼容冲突边 `e=(v_i,v_j,r,m,w)`（类型/理由/置信度）；保留 `w≥τ`（默认 τ=3）；verifier 只看端点+原答；adjudicator 默认原答、替代证据更强才改，非多数票。
- 主结果（6 基准×2 骨干×3 种子）：GPT-5-mini GSM8K 96.56 / MATH 88.89 / CSQA 88.11 / ARC-C 98.55 / MMLU-P 79.78 / GPQA 74.78；DeepSeek-V4-Flash 96.56 / 83.89 / 85.89 / 96.64 / 80.67 / 61.24；CSQA 88.11 低于 MAD-ASD 89.22、iMAD 92.89、MADC 88.44（非全面碾压）。
- 答案转变：GPT-5-mini MATH 错→对 1.33/对→错 .60/净 +.73；GPT-5-mini GPQA 5.80/0.00/+5.80；DeepSeek MATH 2.67/0.00/+2.67；DeepSeek GPQA 3.57/.23/+3.34。
- 同验证预算路由：GPT-5-mini MATH ECG 88.67 vs 平铺 88.00 / 全轨迹 86.67 / 全兼容边 86.33；GPQA 75.22 vs 74.33/70.76/68.97；DeepSeek MATH 83.89 vs 81.55/79.55/78.88；GPQA 61.60 vs 59.82/56.48/56.02。
- 阈值敏感性（GPT-5-mini GPQA）：τ=3 时 2.44 边/题、错→对 5.80%、对→错 .00%、准确率 75.22；τ=2 为 4.10 边、6.47/1.34、+5.13、74.55；τ=1 为 6.85 边、7.14/8.04、−.89、68.53（边多反而引入误改）。
- 裁判介入率：GPT-5-mini 2.3–12.3%、DeepSeek 3.4–17.3%，保留边 .14–3.67 边/题（选择性验证而非逐题重评）。
- 边界：仅短可验证答案；字段级而非句级定位；未用图传播/路径推理；置信度是序数非概率；验证次数减少不等于总 token 降低；简单题的成本收益可能不划算。
- GitHub 同类：官方 `asfhkgrfgd/GCL-MAD`（README 给 `src/main.py`、`--data gsm8k --api_model gpt-5-mini` 运行入口）；`tmlr-group/ECON`（辩论-Nash 均衡）；`lkaesberg/decision-protocols`（投票/共识路由）。

### r1663C（DI）澄清提问的动态厌烦成本：阈值＝当前VOI门槛+未来厌烦价，学习型助手会锁死

- 来源：Tammar Shrot，*The Price of Asking Again: Optimal Clarification by AI Assistants When Unneeded Questions Accumulate Annoyance*，arXiv:2612.26901v1（2026-12-16，cs.AI/cs.LG/math.OC；DI_abs 46,182 B `2956eea16381`；DI_html 997,515 B `f1ebd5bbfbc7`；DI_pdf 651,139 B `7b515b869d95`；19 个脚本+模型库见 arXiv ancillary files）。
- 模型：任务歧义率 p、检测器虚警 f/漏检 n、后验 p_s、收益 G=ψ1−ψ0、静态 VOI 损失 `m_s=p_sG`；问题成本 `c(a)=c0θφ(a)+σ`（φ 默认线性 1+γa，σ 为审阅惩罚）、厌烦 `a_{t+1}=r(a_t+ξ_t)`（r 保持率、上限 r/(1−r)）；只有不必要问题惹厌烦时 `q_s=1−p_s`。
- 最优规则：问 iff `m_s>τ_s(a)`，`τ_s(a)=c(a)+q_sλ(a)`，`λ(a)=β[W(u(a))−W(d(a))]≥0`（未来厌烦价；u=r(a+1), d=ra）；静态 VOI 只比 `m_s>c(a)`，仅当路径不进 `c(a)<m_s<τ_s(a)` 带时最优（Corollary 2）；含 σ 时问题预算不等价于常数价格。
- 数值网格：4×5×3×5×3×3×5=13,500 场景/变体，241 格点（加密≤0.47% 误差），4 变体（主/全部问题惹厌烦/σ=.02/延迟增长）。
- 静态规则：主变体 71.3% 在 0.01% 内最优、11.9% 差>5%、median 0%、p90 6.4%；r=.5 时差>5% 仅 0.4%、r=.98 时 21.0%；ask-on-flag 54.9% 差>5%；最大相对超额 38.5%（r=.98、c0θ=.0025、ClarifyGPT）；运行时静态=最优成本 .0185/任务，always ask +156%、never ask +274%。
- 限流器：数所有提问（B=3,L=10）在失败子集 median 超额 57.8%、>5% 占 89%（全网格 87.3%/94%）；只数不必要提问 6.3%/54%（全网格 39.5%/67%）；最佳单一不必要限流对 3.0%/15%——无通用 (B,L)。
- 锁死与补救：先验给 θ=16 质量 .90 时贝叶斯平均学习者 1000 轮不问；3000 任务 BA regret 对 θ=.25/1/4 为 173.94/152.32/97.84；posterior sampling 降至 2.89/4.48/29.71；被动观测 η=.2 降至 1.4/1.8/7.9（首问 16/34/171 轮）。
- 分配/公平：population prior 使 balanced 平均 regret 5.0→0.2，但 mostly-extreme 人群最差 58.0（BA）→PS 9.2；最优平均策略人群成本 median 仅高 6.6%，最差类型 median 高 52%（p90 153%），minimax 降 3.5pp 但人群升 1.1pp。
- 边界：无人类用户数据；厌烦动态/类型/反应模型/σ/β=.99 均为假设或敏感性分析；任务独立、单维歧义、答案正确、每任务至多一问；扩展“工作状态 ω_t 乘成本”未验证。
- GitHub 同类：`LhyJason/elicitor`（期望信息增益选澄清问题）；`anetrebskii/tuplet`（多智能体澄清/规划/执行）；`youyou354/deterministic-agent-kit`（规则决策先补缺再问，最小澄清）；精确标题检索 0 仓。

## 五、本轮 3 个新真独点（双键全库 0 命中）

| 模块 | 独点 | 一手来源 | 可用判据 | 提升层 | 触发词 |
|---|---|---|---|---|---|
| PDI | r1663A 预测决策规则错配：固定读数只买中位数；临界比 τ*=c_u/(c_u+c_o)，超额成本=(c_u+c_o)·D(τ*,r0)（Bregman）；高斯 τ*=.909/.833/.75 价格 2.44/1.60/1.26×；固定中位数贵 43%/51%/41%/7%，消费者侧 τ*-pinball/blend/ACI 找回 96–110% | https://arxiv.org/abs/2612.22554v1 ；https://arxiv.org/html/2612.22554v1 ；https://arxiv.org/pdf/2612.22554v1 | 先分自适应读任意分位 vs 固定标签；部署前算 Price(τ0)；平均 ECE 不能当摘要；价格≥成本 10% 时校验；固定标签训到 τ* 并发布 label→coverage；多消费者汇总临界比；缺货 L≥3 不套 | 工作流+可复用 Skill+工具 | 决策规则错配、fixed readout、critical ratio、newsvendor、Bregman divergence、decision rule matters、median-targeted、label-to-coverage、ACI、forecast consumer |
| TI | r1663B GCL-MAD：三角色结构化字段→类型化认知节点→冲突边 (v_i,v_j,r,m,w) 只留 w≥τ=3→局部验证端点+保守裁决（非多数票）；GPT-5-mini MATH 88.89/GPQA 74.78、DeepSeek 83.89/61.24；GPQA 错→对 5.80% vs 对→错 0%；同预算 ECG 优于平铺/全轨迹/全边 | https://arxiv.org/abs/2612.41017v1 ；https://arxiv.org/html/2612.41017v1 ；https://arxiv.org/pdf/2612.41017v1 ；https://github.com/asfhkgrfgd/GCL-MAD | 仅短可验证答案；字段 schema 固定；图构建器写理由+序数置信度；验证集选 τ；只验边端点；报错→对/对→错/净变化+裁判介入率+边数/题；开放生成/句级定位/成本非更低是边界 | 工作流+可复用 Skill+工具 | GCL-MAD、Epistemic Conflict Graph、epistemic component、认知冲突图、多智能体辩论、局部验证、conflict edge、adjudicator、靶向验证 |
| DI | r1663C 澄清提问动态厌烦：最优问 iff m_s>c(a)+q_sλ(a)，λ 是未来厌烦价；静态 VOI 仅在路径不进 c(a)<m_s<τ(a) 带时最优；13,500 场景静态 71.3% 最优/11.9% 差>5%，r=.98 升至 21.0%；先验 .90 押 θ=16 时 BA 3000 轮 regret 174→PS 2.9/被动观测 1.4 | https://arxiv.org/abs/2612.26901v1 ；https://arxiv.org/html/2612.26901v1 ；https://arxiv.org/pdf/2612.26901v1 | 先算 m_s、c(a)；离线求 λ(a)，否则用静态规则；警惕 lock-out 用 PS/被动观测；限流只数不必要提问且非通用；报最差用户类型与人群平均；厌烦动态是假设无人类数据 | 工作流+可复用 Skill+工具 | clarification、澄清提问、ask-or-assume、annoyance、未来厌烦价、dynamic VOI、lock-out、posterior sampling、问题预算、MDP |

## 六、判重基线

- 写前全库 grep（HEAD `551fdb8`，含 co-learn 与 _toc）：`Preference Alignment for Probabilistic Forecasts`、`2612.22554`、`fixed readout`、`decision rule matters`；`GCL-MAD`、`2612.41017`、`Epistemic Conflict Graph`；`Price of Asking Again`、`2612.26901`、`future annoyance`、`annoyance state` —— 均 **0 命中**（0 files / 0 occurrences）。`lock-out` 亦 0；见 `r1663_sources/dedup_before.txt`。
- 候选级判重：`CAVEAT`/`hypothesis-space inadequacy`（2612.32544）、`SteerGen`/`WO-TDL`（2612.39241）、`Instance-Dependent Conformal Prediction`（2612.15806）均 0 命中但未采用，保留 abs/html 证据；`adaptive conformal inference`/`Bregman divergence` 在库内有既存 conformal/在线学习条款，因此独点不拿 ACI/Bregman 当新名词，只以“决策规则错配与固定读数价格”双键立项。
- 相邻分工：PDI 与 r1658A（Reliability Horizon 重校准部署门）、r864B（Conformal 区间）区分；TI 与 r1658B（CertID 因果识别）、r1656B（权限边界 IPI）区分；DI 与 r1658C（LLM 决策分析边界）、r1641B（理性疏忽）、r1647B（Pandora 保留价）区分。

## 七、落盘清单

- 技能：`meta/pdi-forecasting` 1.84.0→**1.85.0**（500 行）；`meta/ti-critical-reasoning` 2.31.0→**2.32.0**（500 行）；`meta/di-decision-tradeoff` 1.62.0→**1.63.0**（382 行）；各追加 5 行（1 标题路由 + 3 独点 bullet + 1 来源行）；PDI/TI 删 5 个标题后空行腾位，无内容删减。
- 新 reference：`meta/pdi-forecasting/references/r1663A_预测决策规则错配PreferenceAlignment.md`（49 行）、`meta/ti-critical-reasoning/references/r1663B_GCLMAD认知冲突图定位.md`（50 行）、`meta/di-decision-tradeoff/references/r1663C_澄清提问动态厌烦与锁定.md`（51 行）。
- KB：三个 `references/knowledge-base.md` 各追加 `## r1663A/B/C` 路由；模块记忆：`module-memory/PDI/MEMORY.md`、`TI/MEMORY.md`、`DI/MEMORY.md` 各 3 条。
- 根表：`module-memory/00_技能分类总表.md`、`00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md` 版本同步；`_toc/变更记录/2026-12_p5.md` 追加 r1663 小节。
- 证据：`r1663_sources/`（fetch_web.tsv 15 行 / fetch_gh.tsv 18 行 / gh_search.tsv 20 行 / dedup_before.txt / 11 个 search_*.xml / 原始与提取文件）。

## 八、收尾机检

- `python3 _tools/skill_gap_audit.py` → **exit 0**：126 个 SKILL.md；硬缺口 0 / 软告警 0；frontmatter / name / description / 本地引用 / 重复标题 / KB 同步通过。
- `python3 _tools/module_classify.py --check` → **exit 0**：[OK] 十三模块分类一致：13 模块主标签 126 个 / 全库 126 个 SKILL.md。
- `python3 _tools/verify_skill_index.py` → **exit 0**：磁盘 126 技能；§3 分类表 / §4 技能清单 / 附录C 版本表各解析 126 条；missing=0 / phantom=0 / 版本不符=0；三表互账差异=0；8 类游离=0；description 非空缺失=0；旧路径违规=0。
- 行数：三目标 SKILL.md 500 / 500 / 382 行；三新 reference 49 / 50 / 51 行（均 ≤200）；写后受控 md **7,841** 个（写前 7,837 + 4 新 md）。
- 暂存区附加：`git diff --cached --check` → **exit 0**；`python3 _tools/two_layer_audit.py --staged` → **exit 0**：增量扫描 7,201 个 md · 已拆自洽 2 个 · HARD 0 / WARN 0；精确暂存 17 文件（13 改 + 4 新），无 `git add -A`。
