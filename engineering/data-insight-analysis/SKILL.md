---
name: data-insight-analysis
display_name: 数据洞察分析
version: 1.2.5
module: KI
modules: KI,VI
agent_created: true
description: >-
  数据分析板块主线技能：输入原始数据（CSV/TSV/JSON 文件、粘贴表格、SQL 查询结果、SQLite/DuckDB）→
  按五阶段（口径确认→数据探查→指标计算→图表三通道→报告产出）输出带业务结论、指标口径与图表的结构化
  Markdown 分析报告。内置 IQR/z-score 异常检测、同环比、TopN、严谨性检查清单。触发词：数据分析、数据画像、
  出数据报告、看数据、算指标、画图、异常检测、同环比、TopN、csv分析、表格分析、SQL结果分析、数据洞察。
  与相邻技能分工：xlsx 交付格式走 wb-xlsx-delivery；HTML 视觉报告走 visual-report-html；
  文件类型识别路由走 wb-doc-file-intel；实验设计走 wb-experiment-design。
tags: [data-analysis, csv, sql, sqlite, duckdb, markdown-report, charts, pandas]
---

# 数据洞察分析（本地化版）

> **来源与许可**：本地化自 DSH 插件市场 `duyanta123/dsh-data-insight` v0.1.7（MIT，见 LICENSE.upstream-mit）的
> data-insight-runbook，并吸收 `alitrack/dsh-duckdb-skills`（schema 优先工作流）方法学；2026-12-06 按本机环境适配。
> 上游脚本 csv-profile.mjs 原样保留（零依赖、无网络、无子进程）。

## 本机环境适配（优先于上游默认路径）

- **bundled Python（首选大数据路径）**：`C:\Users\26719\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe`，
  自带 pandas 3.x / numpy / openpyxl / XlsxWriter。**>2000 行或多表关联时优先 pandas**（read_csv 自动嗅探分隔符、
  describe()/groupby()/rolling() 一步到位），比逐行 LLM 读快且不出错；无 matplotlib，图表走下方三通道
  （表格/Mermaid/ASCII）或 XlsxWriter 原生图表（交付 xlsx 时）。
- **bundled Node**：`C:\Users\26719\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe`；
  跑 `scripts/csv-profile.mjs` 用这个（node 不在 PATH）。
- **SQLite 路径（本机常备，零安装）**：python 标准库 sqlite3 + `pandas.read_sql`；CSV 也可直接
  `pd.read_csv` 后用 `df.query()` / groupby 做「筛选/分组/聚合」。有 .db/.sqlite 文件时先
  `SELECT name FROM sqlite_master WHERE type='table'` 摸 schema（schema 优先，吸收自 dsh-duckdb-skills）。
- **DuckDB 路径**：`duckdb --version` 可用才走；本机未安装时不静默降级，明确告知可用
  `winget install DuckDB.cli` 安装，或改用 SQLite/pandas 等价路径。
- **GBK 编码**：Windows 下 CSV 乱码时用 `encoding='gbk'` 或 `gb18030` 重读。

把原始数据变成「业务结论 + 指标数据 + 图表」的结构化 Markdown 报告。

## 执行原则（贯穿全程，违反即返工）

1. **每个数字必须有口径**：时间范围、过滤条件、聚合方式、计算公式都要写清楚。
2. **每条结论必须有数字支撑**：禁止无依据的推断；结论引用的数字必须在正文或附录可查到。
3. **区分事实与推断**：数据事实（GMV 环比 -12%）与模型推断（可能受大促错期影响）分开标注，推断要给出依据与置信度。
4. **报告可复现**：附录记录原始数据、处理步骤、算法参数，任何人能按附录重算得到同样数字。
5. **不编造数据**：探查不到的数字不猜；缺失值按下方规则处置并如实记录。

按阶段执行，每阶段有硬性门槛；未过门槛不得进入下一阶段。

---

## 阶段 0：输入受理与口径确认

识别数据源类型，确认分析口径。**门槛：数据已加载 + 口径已确认，才进入探查。**

### 0.1 识别数据源
- **CSV 文件**：用户给路径，或在工作区找 `.csv`/`.tsv`。
- **粘贴表格**：用户直接粘贴的表格文本（含 SQL 查询结果导出）。约定：列用 `|` 或制表符分隔，首行为表头；NULL 写 `NULL`/`null`/空值需说明。
- **DuckDB 直连**：见下方「数据源接入细则·DuckDB」。

### 0.2 确认口径（缺失就用 ask_user_question 一次问清）
- **分析目标**：要回答什么业务问题？（看趋势 / 找异常 / 做对比 / 找 TopN / 综合体检）
- **指标定义**：核心指标（GMV、转化率、留存…）的确切计算公式。
- **时间范围与粒度**：起止日期、聚合粒度（日/周/月）。
- **维度**：按什么分组（渠道/地区/品类…）。
- **过滤条件**：排除哪些脏数据 / 测试数据。

用户说「随便 / 你定」时采用默认：全量数据、日粒度、核心指标按列名语义推断并在报告中明确写出推断依据。

---

## 阶段 1：数据探查

**门槛：探查记录完成，异常数据有处置决定。**

### 1.1 加载与解析
- CSV：用 `scripts/csv-profile.mjs` 探查（优先），或 read 头几行确认结构。
- 编码：优先 UTF-8；出现乱码再按 GBK 重读。分隔符：`,` > `\t` > `;` > `|` 依次尝试，以「列数一致且无单列吞并」为准。
- 记录：文件路径、行数（不含表头）、列数、编码、分隔符。

### 1.2 探查内容（写入探查记录，供附录引用）
- **Schema**：列名、每列推断类型（数值/文本/日期/布尔/ID）。
- **缺失值**：每列缺失数、缺失率；>20% 的列标注。
- **值分布**：数值列（min/max/mean/median/分位数）、文本列（唯一值数、Top 高频值）、日期列（范围与粒度）。
- **脏数据**：重复行、异常格式（日期不统一、数字带单位/千分位）、明显错误值（负数年龄、未来日期）。

### 1.3 异常处置（必须明确决定，写进报告附录）
- 缺失值：删除 / 填 0 / 填均值 / 单独标记——按列语义决定并记录。
- 重复行：去重（保留规则）或保留（说明）。
- 单位不一致：统一单位并记录换算。

---

## 阶段 2：指标计算

**门槛：每个输出数字都有明确口径与计算公式。**

用确定性规则计算，禁止每轮自创算法。可用 `scripts/csv-profile.mjs` 或让 LLM 按规则手算（大数据量优先脚本，避免算错与上下文爆掉）。

### 2.1 汇总统计
总数、求和、均值、中位数、标准差、min/max、分位数（P25/P50/P75/P90）。

### 2.2 同环比（基准期规则写死）
- 环比：本期 vs 上一期（日环比=昨天；周环比=上周；月环比=上月）。
- 同比：本期 vs 去年同期；跨年数据缺失时降级为「不可算，记录原因」。
- 增长率公式：`(本期 − 基期) / 基期 × 100%`；基期为 0 时标注「不适用（基期为 0）」。

### 2.3 TopN
- N 默认 5（报告空间有限），用户可指定 5/10/20。
- 按指标降序；并列时都列出并标注并列名次。

### 2.4 异常值
- 数值列：Z-score 法 `|z| > 3` 判定异常，同时给出 IQR（1.5×IQR）对照；口径写进附录。
- 报告中异常值列出「值 + 所属维度 + 判定依据」，不做无依据的归因猜测。

---

## 阶段 3：图表呈现（三通道）

**门槛：图中每个数据点都能在正文或附录表格找到，禁止图表与数字不一致。**

三通道规则见 `docs/chart-spec.md`，要点：
1. **主通道**：Markdown 表格 + 关键数字——永远可靠，任何查看器都渲染。
2. **次通道**：Mermaid（趋势用 `xychart-beta`、占比用 `pie`），标注「需 Mermaid 渲染器」；DSH Web GUI 不渲染 Mermaid，主通道表格必须能独立撑起报告。
3. **兜底**：ASCII 条形图（code block 内），纯文本处处可读。
- **禁止**手写 SVG（易错、难维护）。

---

## 阶段 4：报告产出

**门槛：严谨性检查清单全过。**

### 4.1 模板与检查清单
严格按 `docs/report-template.md` 的骨架与严谨性检查清单产出，固定结构：
核心结论 → 数据概况 → 关键指标 → 趋势与对比 → TopN 与异常 → 风险与建议 → 附录（口径与可复现说明）。

### 4.2 硬性要求
- 核心结论 3–5 条，每条带具体数字。
- 「风险与建议」中事实与推断分开标注。
- 附录含：数据源、时间范围、过滤条件、缺失/重复处置、算法与参数、图表数据表。
- 报告以 Markdown 文件落盘到工作区（文件名如 `data-insight-report.md`），并汇报路径。

---

## 数据源接入细则

### CSV 文件
- 优先 `node scripts/csv-profile.mjs <file.csv>` 出探查报告，再按口径计算。
- 大文件（>2000 行）：先探查，指标计算交给脚本/DuckDB，不要让 LLM 逐行读全文（会爆上下文）。

### 粘贴表格 / SQL 查询结果
- 直接按上述阶段 1 解析（表头 + 分隔符 + 类型推断）。
- 若来自 SQL：记录来源查询（脱敏后写入附录），确认是否已聚合。

### DuckDB 直连
- **启用检测**：`duckdb --version` 可用才走直连；不可用时 CSV/粘贴仍全功能，直连路径明确告知「需安装 DuckDB（Windows：scripts/setup-duckdb.ps1，macOS/Linux：scripts/setup-duckdb.sh；或按官方文档 https://duckdb.org/docs/stable/clients/cli/overview 自行安装——Windows 可执行 winget install DuckDB.cli，macOS 可执行 brew install duckdb）」，引导用户安装，不静默降级。
- **安全红线（必须遵守）**：
  - 连接库文件 / 远程库时一律 `-readonly`（v1.5.5 实测会拦截 INSERT/CREATE 等写语句），禁止任何写库 / 建表 / 破坏性语句。
  - 连接串走环境变量 `DATA_INSIGHT_DB_URL`，禁止把密码写进命令或报告。
  - 查询加 `LIMIT`（默认 5000），列宽截断；超限提示分批。
- **调用方式（直接调 CLI，勿写 Node spawn 包装——规避沙箱子进程管道 EPERM；已在 v1.5.5 实测）**：
  - CSV/Parquet 直接查（无库文件，**不加 `-readonly`**——不带库文件时 CLI 打开内存库，`-readonly` 会报 `Cannot launch in-memory database in read-only mode`；仅执行 SELECT，无持久化写入）：
    `duckdb -csv -c "SELECT * FROM read_csv_auto('data.csv') LIMIT 100"`
  - 库文件 / 远程库（`-readonly` 强制只读，连接串走环境变量）：
    `duckdb -readonly -csv -c "SELECT ... LIMIT 5000" "$env:DATA_INSIGHT_DB_URL"`（POSIX shell 为 `"$DATA_INSIGHT_DB_URL"`）

---

## 沙箱与环境约束（重要）

- 运行环境受 DSH 文件沙箱限制：读写尽量落在工作区内；`workdir` 必须指向已存在目录。
- **不要写 Node 脚本去 spawn 子进程**（如脚本内调用 duckdb/ffmpeg）：confined 模式下子进程管道捕获会报 `EPERM`。duckdb 由 runbook 指引通过 shell 工具直接调用；`csv-profile.mjs` 只做纯文件读写与计算，不 spawn 子进程。
- 需要联网查数据字典 / 口径时用 web_search，不臆造。
- **本技能包内脚本除 DuckDB 安装脚本外不发起任何网络请求、不下载二进制文件**：`csv-profile.mjs` 仅做本地文件读写；`setup-duckdb.ps1` / `setup-duckdb.sh` 仅在用户明确要求安装 DuckDB 时由用户运行，从官方渠道（winget / brew / duckdb.org / GitHub release）下载 DuckDB CLI。

## 例外与裁剪

- 极小数据（≤50 行、≤10 列）：可跳过脚本，LLM 直接探查与计算，但五阶段门槛不豁免。
- 用户明确只要「快速看一眼」：产出精简版（核心结论 + 关键指标表 + 一个图表），但严谨性清单中「结论有数字、区分事实/推断」不豁免。

## 参考文档

- `docs/chart-spec.md`：三通道图表规范与代码示例。
- `docs/report-template.md`：报告骨架与严谨性检查清单。
- `scripts/csv-profile.mjs`：零依赖 CSV 探查脚本。

## r1449A-1 · 流程跑通不等于结论有支撑：阶段 2 后加一道"结论支撑链"复核（来源：arXiv 2612.26972《StatValidBench: Benchmarking Statistical Conclusion Support in Data Analysis Agents》，2026-12-17 提交，72 个受控模拟任务 × 6 类统计设定 + 20 个公开数据任务（专家确认答案键），6 模型，2026-12-19 r1449A 实拉；逐串判重 `2612.26972` 0 · `结论支撑` 0 · `operational success` 0 · `可执行分析` 0）
- **★"跑完了"和"结论成立"是两件事**：数据分析 agent 的常规评测只看是否执行了代码、走完了工作流；操作成功**不保证**最终统计结论在既定研究条件下能从数据里推出来。
- **★支撑链是四步而不是一步**：①**重建统计目标**（研究条件→目标量/比较组/假设）→②执行一次预设分析（答案键由同一套预设分析重算，不靠事后挑结果）→③记录"决策相关"证据（哪个数支撑哪个判断）→④**定稿前验证证据→答案这条链**。
- **★实测**：模拟任务 432 题上，答案支撑率 **320/432（74.1%）→369/432（85.4%）**，六个模型、六类统计设定**全部正增益**；对三种对照脚手架、四个模型，在模拟与公开数据两类任务上均为该模型最高支撑率。
- **判据**：报告里每条统计结论都写四栏——目标量 / 分析方式 / 决策证据 / 支撑判定；缺"支撑判定"就只能写"已执行"，不能写"结论成立"。跑通脚本、图表能出，都不构成支撑证据。
- **提升层**：工作流（分析收尾复核）/ 可复用 Skill（结论支撑四栏表）。触发词：结论支撑、operational success、预设分析、证据到答案、StatValidBench。

## r1450C-2 · 从"指标异常"到"可核验解释"要走四步：滞后因果 → 候选排序 → 外部证据核验 → 带证据叙述（来源：arXiv 2612.27764《Causal Health Agent: From Wearable Sensor Anomalies to Evidence-Grounded Explanations》，2026-12-17 提交，纵向智能手表数据 + 组件级评估 + 自动评估与医师评估，2026-12-19 r1450C 实拉；逐串判重 `2612.27764` 0 · `滞后因果` 0）
- **★异常检测只回答"变了"，不回答"为什么"**：把异常直接翻译成解释，等于把相关性冒充因果；真正缺的是"哪个上游因素、在什么时间差上、有没有外部依据"。
- **★四步链条可复用**：①带**滞后**的时序因果结构（原因可能早于异常若干天，不能只看同期）②对候选上游解释**排序**③把每条候选路径拿去**外部证据核验**（哪些链路有文献/权威依据、哪些没有）④生成**逐条带证据**的叙述；检索策略要单列评测，不能混在最终叙述里算总分。
- **★叙述的每条因果声明都必须可回溯**：没有外部依据的链路要在文本里标"未核验/仅为候选"，不能与有依据的并列陈说。
- **判据**：做归因型分析（数据异常、业绩波动、故障复盘）时，输出四栏——滞后窗口、候选上游排序、每条的证据来源、未核验项；只给结论不给滞后窗口与证据来源的，按"猜测"处理。
- **提升层**：工作流（归因分析）/ 可复用 Skill（异常→解释四步卡）。触发词：滞后因果、候选排序、证据核验、带证据叙述。

## r1482B-1 · 图表"自审"要拆成四问，且最强模型自动修复也只全修 47.4%（来源：arXiv 2610.02399《VisAudit: Evaluating Multimodal Agents for Visual Diagnosis and Repair》，1,900 张带缺陷图 + 300 张本来正确的图，21 种图型 / 10 类缺陷，2026-12-20 r1482B 实拉 abs；双键判重 `2610.02399` 0 · `VisAudit` 0 · `autonomous repair` 0）
- **★四问缺一不可**：① 认得出"这张图不对"；② 判断该改什么；③ 改的时候**不破坏本来正确的部分**；④ 改完**能验证修复是否真的成功**。四问分别对应诊断 / 定位 / 修复 / 复核，任何一问缺失，"看起来修好了"都不可信。
- **★评测要放"本来正确"的对照样本**：VisAudit 在 1,900 张缺陷图之外另置 **300 张正确图**，专门测"会不会把没坏的地方改坏"；只测缺陷图会让"过度修改"永远不被扣分。
- **★能力现状**：最强多模态模型在 autonomous-repair 轨只**完整修回 47.4%**——图表自审不能默认"模型看一眼就懂"。
- **★判据**：图表交付前按四问走一遍，第③④问必须留证据（改动前后对照 + 复检结论）；只报"发现几处问题"不算自审。
- **提升层**：工作流（图表验收四问）／可复用 Skill（图表自审清单）。触发词：VisAudit、图表自审、autonomous repair、过度修改、正确对照样本。

## r1482B-2 · 图表的最后一公里是"进版面"不是"出代码"：风格从已录用图蒸馏、在目标版式里渲染到放得下、元素级句柄（来源：arXiv 2606.09174《Demonstrating chart-plot: Closing the Last Mile of Academic Chart Generation》，三种图型案例 + 小型用户研究，2026-12-20 r1482B 实拉 abs；双键判重 `2606.09174` 0 · `chart-plot` 0 · `style skill` 0）
- **★问题定义**：LLM 能把意图翻成能跑的 matplotlib 代码，但图**很少能不返工就进论文**——难点不是"生成图代码"，是"发表级图表"：看着像顶会图、经得起目标版面、能按作者精确修改。
- **★三个组件**：① **风格技能**：从目标场合**已录用的图**里蒸馏成一段文本风格技能，生成时条件化在它上面（不是靠"高级感/简洁"这类形容词）；② **部署感知渲染环**：在目标 LaTeX 上下文里编译渲染，反复改到版面约束满足为止；③ **结构化编辑层**：每个图表元素暴露成可直接操作的句柄，改元素不用重生成整图。
- **★判据**：交付图表时给"能在目标版式里放下"的证据（编译/渲染过一次），别只交代码；风格要求先找 3–5 张已录用样本蒸馏成可复用文本，再谈调整；元素级修改优先，整图重生是最后手段。
- **提升层**：工作流（图表交付闭环）／可复用 Skill（风格蒸馏模板）。触发词：chart-plot、style skill、部署感知渲染、版面约束、元素句柄。

## r1520A-3 · 失败归因先按"维度组合"聚合再下钻：单个 harness 的异常只在 model×harness×结束状态 的单元格里显形

- **来源**：HF `harness-hub`《Introducing Oppi: A Pi plugin optimized for the harness leaderboard》`https://huggingface.co/blog/harness-hub/introducing-oppi-a-pi-plugin-optimized-for-the-har`（188,625 B，2026-12-22 r1520A 实拉；逐串命中 `we have analysed the agent trajectories of the leaderboard (about 2.4 TB today)` / `over 150,000 trajectories` / `SELECT model, count(*) AS n, count(*) FILTER (WHERE exception = 'NonZeroAgentExitCodeError') AS nonzero_exit` / `On Flint, 208 of 594 attempts end with a non-zero exit, against at most 28 of 1,188 on the other models` / `raises Pi's resolve rate ... from 50.4% to 53.6% (+3.2 points)`）
- **★先聚合到单元格，再读单条**：15 万条轨迹不逐条看——按 `model × harness × 结束状态(exception/outcome)` 聚合，一眼看出哪个组合的分布离群：Flint 上 **594 次里有 208 次非零退出**，其他模型 **1,188 次里最多 28 次**。离群单元格才是下钻入口。
- **★"某模型差"常是"某 harness 配错"**：原文举出的实例是 harness 给纯文本模型发图片、开关默认关掉了历史思考轮——**能力差异其实是接线错误**。→ 判据：先按 harness 分组看同一模型的名次是否翻转；翻转即查配置，不要先归因模型。
- **★harness 层改动要能被量化**：一个约 400 行的插件把通过率从 **50.4% 抬到 53.6%（+3.2pp）**，够不够值由"是否跨模型均值稳定"决定，不是单模型跑一次。
- **判据**：失败排查的报表至少含"按 harness 分组的结束状态分布"一栏；只有总成功率、看不清分组分布的报表不足以做归因。
- **提升层**：工作流（失败归因的聚合维度）／工具（分组聚合查询模板）。触发词：轨迹聚合、非零退出分布、harness 级配置错误、离群单元格、分组归因。

## r1532A-2 · 成本报表三条硬口径：两套账不许合并、缺失分三态、时间口径必须声明 · 来源：docs.openclaw.ai `concepts/usage-tracking`（27,126 B），r1532A 实拉

- **★服务商报的用量与本地的估算，是两套账，永不合并**：原文 `It never estimates provider billing`，且 `Provider-reported totals are not combined with local session estimates`；订阅凭据给的是**套餐配额窗口**（`X% left`），管理凭据给的是**组织账单**（今日/7 日/30 日花费、top 模型、成本分类），两者优先级不同——管理凭据**优先**于套餐配额。→ 判据：**报表里必须标清这一行数字的账本来源**；把本地 token 估算和账单数字加起来，是最典型的一类"看起来精确的错数"。
- **★缺失要分三态，不能都写成 0**：`—` 表示**还没有汇总**，`Unpriced` 表示**没有可用价格**，而**记录下来的 0 成本仍然显示为 0**。→ 判据：**"零花费"与"算不出花费"是两件事**；把未知折叠成 0，会让月度合计看起来比实际低。
- **★部分完成的总数必须自我声明"不完整"**：页面先给已提交的总数、后台继续更新；单次报告最多等 **15 s**，超时后标记为 partial，原文 `Partial totals are not complete billing totals`。→ 判据：**报表要给"完整性状态"字段**，而不是让读者从数字大小猜；范围太大就收窄重算，而不是硬凑一个总数。
- **★归属维度要写清"按谁归"**：`Started by` 按**会话创建者**分组，不是按本回合参与者、也不是按服务商账号；没有记录创建者的会话显示成 `Unattributed`；混合服务商会话里的 `modelProvider`/`model` 只是**代表值**，真正的归因要看 per-provider 明细。→ 判据：**"谁花的钱"这类结论必须先说按什么维度归**，否则同一份数据能得出两种责任划分。
- **★时间范围默认 UTC，要按本地日就必须给 IANA 时区**：`usage.cost` 与 `sessions.usage` 默认按 UTC 解释日期范围；`mode: "specific"` 时可给合法 `timeZone`（如 `Europe/Vienna`）以跟随本地日历日与夏令时，且**时区优先于遗留的 `utcOffset`**；没有时区时，固定偏移必须落在 `UTC-12:00`～`UTC+14:00`，非法直接 `INVALID_REQUEST`。→ 判据：**"本月花了多少"必须先钉时区**；跨时区团队报同一个数会差一天。
- **★被删/被冷存的会话仍在总数里，但可能不在明细分位里**：删除的会话保留在总览与成本总计中、退出会话表与渠道分组；明细 p95 不含已删/冷存会话的回合，但平均/最小/最大仍含它们——一个范围里只有这类回合时会**报 0**。→ 判据：**总数和分位数出自不同分母**，别拿 p95=0 当"没有流量"。
- **判重**：本条管**计量账本的口径纪律（两账不合并／缺失三态／完整性自述／归属维度／时区）**；与 §阶段 0 口径确认（业务口径）分工：那条管指标定义，本条管**数据来源与完整性的诚实性**，重叠约 25%。
- **提升层**：工作流（成本与用量报表）／可复用 Skill（口径声明四问：哪本账、缺的是什么、完整吗、按谁归）。触发词：两套账不合并、never estimates billing、Unpriced vs 0、partial totals、Started by 归因、IANA timeZone 优先、p95 报 0。
## r1575B-3 · 局部不可读不许让整体消失：坏项并列报告，可验证项照常给出（来源：docs.openclaw.ai `releases/2026.11.13`，14,006 词，2026-12-24 r1575B 一手实拉；逐串命中 `hiding the entire recovery-set list when one capture directory, capture root, or parent folder is unreadable` / `Unreadable entries are now reported beside the recovery sets that can still be verified`）
- **★部分失败的报告形态**：一个目录/父目录不可读就让**整份恢复集列表消失**，用户看到的是"没有备份"，实际是"有一条读不了"；正确形态是**坏项单列、可验证项照常给出**。
- **★判据**：报告必须区分"已核验 / 不可读 / 不存在"三态，"列表为空"与"列表读不出来"在文案上必须分开，否则会把可恢复误判成无备份。
- **★与 §r1532A-2 分工**：那条管数值口径（缺失三态、partial 自声明），本条管**集合级部分失败**（一条坏项不得吞掉整个列表），重叠约 45%。**提升层**：工作流（部分失败报告）／输出校验（三态文案）。触发词：一条不可读、整表消失、坏项并列、空与读不出。
