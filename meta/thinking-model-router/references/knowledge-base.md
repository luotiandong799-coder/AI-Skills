# 知识库 · thinking-model-router（来源核验 / 同类对比 / 取舍）

> 建档：2026-12-21（Asia/Shanghai）。所有仓库数字来自已接入 GitHub 工具实拉 + 本地 `git clone --depth 1` 逐文件核对；星数会变动，记录的是检索当日值。

## 1. 主来源：`tjboudreaux/cc-thinking-skills`（实拉核验）

| 项 | 实测值 |
|---|---|
| 仓库 | https://github.com/tjboudreaux/cc-thinking-skills |
| 描述 | 28 eval-informed mental models and critical-thinking skills for Claude Code, GitHub Copilot, Codex, Cursor, and other Agent Skills-compatible tools |
| License | MIT（Copyright (c) 2025 TJ Boudreaux） |
| 主语言 / 体量 | JavaScript；仓库约 3.7 MB |
| 创建 / 最后推送 | 2026-01-28T07:14:12Z / 2026-08-07T18:53:22Z（本地浅克隆 HEAD `7b8fece345dfaa11773be7152ccd194589cb5437`） |
| 社区指标（检索日） | 1,821★ · 201 forks · 6 open issues |
| 结构 | `.claude-plugin/`、`.github/`、`AGENTS.md`、`CLAUDE.md`、`CONTRIBUTING.md`、`LICENSE`、`README.md`、`analysis/`、`assets/`、`evals/`、`experiments/`、`scripts/`、`skills/` |
| 技能 | `skills/thinking-*/SKILL.md` 共 28 个，合计 1,544 行（单个 44–89 行，2.6–6.1 KB） |
| 安装 | `npx skills add tjboudreaux/cc-thinking-skills`（可加 `--all`）；或 Claude Code 插件 marketplace；或 clone 后复制 `skills/*` 到 `.agents/skills` |
| README 自述 | “Do these skills guarantee better model accuracy? No.” |
| 关键文件 SHA | README `2faac2f9be0626f408bcf184276f3c2693ba7cb3`（7,644 B）；AGENTS.md `e0b112df8506ef58ee002fde6e7e535ca2324c44`（4,927 B）；LICENSE `4ead38f9978d6ca578345aec423a597df2f7bb29`；analysis/AUDIT.md `7c7dfdef15738d54627174e7310c4426d2f03ee0`；thinking-model-router/SKILL.md `517905df9f03a3b260b759a37e5f3ed38f09d30d`（6,125 B） |

**28 个技能目录**：bounded-rationality、circle-of-competence、cynefin、effectuation、first-principles、five-whys-plus、jobs-to-be-done、kepner-tregoe、lindy-effect、map-territory、margin-of-safety、model-combination、model-router、ooda、opportunity-cost、pre-mortem、probabilistic、red-team、reversibility、scientific-method、second-order、socratic、steel-manning、systems、theory-of-constraints、thought-experiment、triz、via-negativa。

**统一骨架**：frontmatter `name`、`description`（触发条件 + 机制）、`disable-model-invocation: true`；正文五段 When to Use / When NOT to Use / Procedure（编号，末尾带 stop condition）/ Output（结构化模板）/ Verification（Falsify-stop + Over-application guard）。

## 2. 原仓自审结论（`analysis/AUDIT.md`，原文数字，不得美化）

| 项 | 值 |
|---|---|
| Global validity / disposition | `provisional` / **`no_automatic_elevation`** |
| Elevate / AUTO-RETAIN | **0 / 0** |
| Active / deleted skills | **28 / 11**（11 个被其他机制吸收后删除，如 inversion→pre-mortem、bayesian/fermi→probabilistic、feedback-loops/leverage-points/archetypes→systems） |
| Manual-only | **28**（全部禁止模型自动调用） |
| `portfolio-v1` | `run_status=no_run`，`model_calls=0` → 决策不合格，quarantine 全部 28 个；**“零调用”不是已测得的零效应** |
| `workflow-v1` | `run_status=no_run`，`model_calls=0`，24 例功效不足 → 删除 workflow 机器，保留研究包 |
| 历史最好方向 | `scientific-method`：skill 0.925 vs placebo 0.885，Δ **+4.0pp**，n_scored=426，McNemar p≈0.00048 → 状态 `significant_below_utility_margin` / `manual_only_directional_not_elevate` / provisional |
| 其他历史行 | five-whys +1.5pp（n=199，p≈0.546 ns）；occams +0.5pp（n=199，p=1 ns）；workflow 对比 −0.5~−4pp 不等；另有 14 个 unmeasured、6 个 null_or_no_lift、4 个 ceiling、1 个 directional_ns、1 个 negative、1 个 null_ns |
| 效用门槛 | AUTO-RETAIN 需 lean-vs-none ≥ **+5pp** 且 multiplicity-adjusted 单侧 95% 下界 > 0；3–5pp 区间（含 sci-method +4）只算 manual-only directional |
| 声明限制 | “No public ‘proven / validated / improves / eval-informed / auto-invoke’ claim is authorized.” 历史结果存在评分/安慰剂/归档缺陷，属 provisional |

→ 本技能据此只把原仓定位为“结构化流程与防漏提问库”，**不在 description/正文宣称提升准确率**。

## 3. GitHub 同类检索（2026-12-21，通过 GitHub 工具实拉）

检索式：`thinking skills claude in:name,description,readme`、`mental models skills agent OR claude OR codex in:name,description,readme`、`topic:mental-models`、`topic:critical-thinking skills`（各取 stars 降序）。候选很多是通用 skills 集合或 awesome list（如 `mattpocock/skills`、`affaan-m/ECC`、`addyosmani/agent-skills`、`hesreallyhim/awesome-claude-code`，与“思考模型库”不属同一类）；与本题最相关的是：

| 仓库 | 星数（检索日） | License/语言 | 定位（实拉） | 可借鉴 | 处置 |
|---|---|---|---|---|---|
| `tjboudreaux/cc-thinking-skills` | 1,821★（201 forks） | MIT / JS | 28 个思考模型 Agent Skills，带 evals 与审计 | 五段骨架、NONE 优先路由、5 维评分门、组合冲突规则、Falsify-stop + 防过度套用、诚实审计口径 | **主来源**，内化为本技能 |
| `mattnowdev/thinking-partner` | 246★ | MIT | 150+ 模型 / 17 学科；6 个思维状态 GT0–GT5 诊断；7 对认知操作（Decouple/Re-couple 等）；6 步确定性流程；反模式 | “先诊断思维状态/取向，再选模型”；认知操作对思路；anticipation of orientation capture | 只吸收“状态诊断 + 操作对”思想，**不搬 150+ 清单** |
| `product-on-purpose/thinking-framework-skills` | 32★ | Apache-2.0 / JS | 66 框架 + 4 工具 + 9 recipes，v0.26.0；S/M/P/V/A/C/X 证据分级；7 个争议框架 caveat-first、显式请求；每技能产出具体工件（风险登记/选项矩阵/论证图）；“premortem 30%”系误传；仅 11 个达 S/S-M | 证据分级、争议框架、不洗统计、工件化、授权入库门槛；Router eval 的 `none` 答案键 | 吸收证据分级与争议框架政策进 §七/§G |
| `human-avatar/skills-for-humanity` | 252★（29 forks） | JS / Claude Code plugin | 历史上严谨思想家的结构化推理方法，打包为 Claude Code skills | 定位相近（历史思想家方法包） | 仅登记，未细读，不并 |
| `alexyc9381/court-skill` | 521★ | 开源 / Python | “12 个 Claude 陪审团审判一个想法”多 agent 辩论 | 多 agent 对抗评审的另一种实现 | 不并（多 agent 辩论 ≠ 单 agent 路由层） |
| `alchaincyf/nuwa-skill` | 40,889★ | — | 蒸馏个人“认知操作系统”（心智模型/决策启发式/表达 DNA） | 个人风格蒸馏 | 不并（persona 蒸馏，非模型目录/路由） |
| `lukasz-madon/awesome-concepts` | 648★ | awesome list | 法律/原则/心智模型/认知偏差概念清单 | 概念清单 | 不并（非 agent skill、无程序/验收） |

其他同题但未细读的仓库（仅登记，**未核实内容**）：`tronghieu/agent-skills` 140★、`malkreide/socratic-method-skill` 58★、`syzkillall/comprehensive-thinking-skill` 48★、`wanikua/thinking-skills` 25★、`Halfofthesky/logic-reasoning-skills` 24★、`alchaincyf/munger-skill` 423★（人物视角）、`arinova-ai/skills-cc-thinking-skills`（0★，cc-thinking-skills 的 prompt-only 衍生）。

## 4. 内化取舍（做了什么、没做什么）

**吸收并重构**：
1. 路由元系统（NONE 优先、五维权重门槛 30/20/15/15/20、问题匹配≥4 且加权≥3.5、最多 3 个、领域速查）→ SKILL §三。
2. 组合协议（先写盲点、不同 `unique_question`、预声明 pattern 与 conflict rule、只综合一次、删模型检验）→ SKILL §四。
3. 28 个模型卡：中文压缩机制 + 步骤骨架 + 输出 + 证伪/停 + 防滥用 → `references/thinking-model-cards.md`；重点保留各模型原仓最硬的“独立机制”（如 five-whys-plus 分支因果集 + 反事实、pre-mortem 反向分析 + 检查点、red-team 反编造闭合门、triz 分离优先于折中、systems 偶数负链=强化/奇数=平衡、TOC Exploit→Subordinate→Elevate→Recheck、scientific-method 区分度×便宜度）。
4. 每次调用的统一验收：Falsify/stop + Over-application guard + 可改变行动检查 → SKILL §八。
5. 证据分级 S/M/P/V/A/C/X 与 7 个争议框架清单 → SKILL §七 + cards §G。
6. 补强：`thinking-partner` 的“先诊断、再选模型”思想落为 §三 第 2 步刻画（domain/problem_type/constraints）；`thinking-framework-skills` 的“工件化”落为 §二 原则 5。

**明确不做**：
- 不逐条搬运原仓英文条文 / 不建“读一遍就懂”的清单文化；模型卡是机制骨架，用时按需展开。
- 不引入 150+ 模型大目录（维护与选择成本高于收益）；已有 `ti-critical-reasoning`、`di-decision-tradeoff` 等深潜技能，本技能只做调度层并写明分工（SKILL §九）。
- 不给任何模型标注“已验证提升准确率”；不引用无出处的“效率提升百分比”。
- 不把 `model-router` 理解成 LLM/网关/多模型切换（那是用户已明确剔除的方向）；它是“思考模型的选用与组合”。

## 5. 复核与维护

- 复核源仓：GitHub 工具 `get_file_contents` / 本地 `git clone --depth 1 https://github.com/tjboudreaux/cc-thinking-skills.git`，优先看 `analysis/AUDIT.md` 与 `analysis/evidence.json`（JSON 与叙述冲突时以 JSON 为准）。
- 同类复查关键词：`topic:mental-models`、`topic:critical-thinking skills`、`thinking skills claude`、`mental models agent skills`；星数与更新时间会变，写汇报时注明检索日期。
- 若原仓未来把某个模型从 `provisional` 升级，需同步重跑本技能的证据口径段（SKILL §七、cards §G）；在此之前保持“结构化流程”定位。