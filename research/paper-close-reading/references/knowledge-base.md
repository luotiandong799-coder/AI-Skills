# knowledge-base｜research/paper-close-reading 证据与同类核验档案

## r1565A 单篇论文精读核验档案（2026-12-23，来源一手实拉记录）

### r1565A-1 视频源解析与覆盖契约依据

- 抖音短链 `https://v.douyin.com/rfVD_qKkXQ8/`（作者「AI情报站」，标题《读Paper别只会让AI总结了》）解析到视频 `https://www.douyin.com/video/7722393069923994930`，时长 `49.552s`（工具 meta 字段拼写 durition），分辨率 `640x360`。ASR 标题与文案核心：三层读文献——①重建研究过程（研究路径、关键决策与方法分叉点）②深挖实验依据（逐图逐表查证据、结论边界与未解决问题）③生成研究启发（可验证实验方案、连放弃条件都考虑）。抽帧 16 帧确认画面为 `N-tongxue/norman-skill` GitHub 页面（URL 栏、左侧目录 `norman-fig2ppt`、`norman-figure`、`norman-humanize`、`norman-manuscript-audit`、`norman-paper-reading`、`norman-paper2ppt` 等可辨），口播提到的「理论文章→定理和证明、方法文章→数据和验证实验」对应画面末帧「将理论文章转化为定理和证明 / 方法文章转化成数据和验证实验」，在 SKILL.md 中落成 S1 按论文类型选精读单元。
- 纠错留痕：画面第 4 帧字幕把「关闭快速模式 Fast mode」混在精读剪辑里，但实拉 `README.md` 原文核对，`模型设置提示：使用本技能时，请关闭模型的“快速模式（Fast mode）”` 位于 `## 🎨 论文图片矢量化` 小节，属于 `norman-fig2ppt`，**不是** `norman-paper-reading` 的使用前提；`norman-paper-reading/SKILL.md` 实际原文是 `Speed changes execution, not requested completeness`。已在 SKILL.md §八 显式纠正，避免用户误操作模型开关。
- 模式与覆盖契约实拉锚点（`norman-paper-reading/SKILL.md`）：
  - `An unqualified summary uses quick; an unqualified whole-paper analysis ... uses deep.`
  - `Respect requests for summary only, no extensions, or strict brevity; focused explanations do not automatically acquire a whole-paper plan. Preserve explicit or established mode/coverage in follow-ups. Speed changes execution, not requested completeness.`
  - `Abstract-only access permits a labeled quick assessment, not full-paper reading.`（→ 本技能落成 `ABSTRACT_ONLY_MODE_OVERFLOW` 硬错误）
  - `Reuse extracted text, source maps, inspected images, and evidence only after checking source identity/version, fingerprint where available, and coverage. File existence proves neither freshness nor inspection.`（→ S0 指纹与覆盖核对）
  - `Label results not yet visually checked as author-reported.` / `rendering alone is not verification`（→ 未目视复核标「作者自报」）
  - 许可与供应链边界：根目录 `/` 列表只有 `.gitattributes`、`README.md`、`assets/` 与 8 个技能目录，无 `LICENSE`；`norman-paper-reading/` 目录只有 `README.md`（4,339B）、`SKILL.md`（13,182B，SHA `04c565afea495fd20fa2f127d3af47e5d054e5a8`）与三个二进制：`norman-paper-reading.exe`（30,598,656B）、`-macos-arm64`（38,707,298B）、`-macos-x64`（39,140,368B）。引用的 `references/reading-workflow.md`、`paper-types.md` 等均打包在闭源 exe 内（`read <resource>` 读取）。为免运行无源码无许可授权的二进制，本次**未下载 exe、未执行**，其内置细目（如 paper-types.md 完整条文）标记「未直接读取（封装于闭源二进制），仅按 SKILL.md 已公开摘要与自身方法独立推导」。作者声明：小红书「N同学」，抖音/B站「耐心的N同学」（清华在读博士生自称，未独立核实身份，仅作来源记录）。

### r1565A-2 同类检索与理由溯源 / 分析单位依据

- GitHub 同类检索均用 GitHub OAuth 工具（`search_repositories`、`get_file_contents`、`search_code`）实拉，未用 curl/raw：
  - `K-Dense-AI/scientific-agent-skills`：61,497★、5,356 forks，主分支 HEAD `e4e38c16181e688f379e7fbe287a9fae882b447d`。根目录 `LICENSE` 路径未找到（`get_file_contents` 仅解析出子目录测试 fixtures 的 LICENSE），但 `skills/scientific-critical-thinking/SKILL.md`（v1.5，2026-10-01 last-reviewed）frontmatter 明写 `license: MIT license`，`skills/peer-review/SKILL.md`（v2.4）frontmatter 明写 `license: MIT` → 许可状态记为「技能 frontmatter 声明 MIT，根 LICENSE 文件未在根路径找到（未逐一核验其余 170+ 子目录文件级许可）」，故只提炼原则并用中文独立撰写。
  - `scientific-critical-thinking` v1.5 关键锚点（支撑 D 卡前置单位闸与红线 1）：
    - `Fix the question and unit... Distinguish descriptive, predictive, and causal claims. Identify the independent experimental/sampling unit.`
    - `Good fit or optimizer convergence does not establish a uniquely identified parameter or a causal effect.`
    - `Keep missing reporting separate from evidence that a procedure was not performed.`（→ 未报告≠未做）
    - `Reporting completeness, risk of bias, and certainty of a body of evidence answer different questions... do not turn checklist counts into a quality score.`
    - `Different outcomes in the same trial can have different bias judgments.`（→ 偏倚落到结局/时间点/估计值，非整篇一票否决）
    - `Apply Consistent Standards: Don't apply stricter standards to findings you dislike.`
    - 批评比例原则：区分 critical / important / minor，给出来源位置、观察、后果、不确定度与可行补救；每个条目给「位置+观察+标准依据+为何重要+请求行动」。
  - Norman D01 原文锚点：`Design decisions (D01): problem, choice, sourced author rationale or labeled analyst inference, feasible alternative, possible effect. Do not invent motives or fill quotas.` → 本技能扩展为三态枚举 + 替代方案「发表时点可行」防后视镜偏倚 + `alternative_cost` 连锁代价必填（本技能认为只写 possible effect 太泛，容易写成空话）。

### r1565A-3 证据对齐 / 等效红线 / 输出最小化依据

- `peer-review` v2.4（MIT frontmatter）关键锚点（支撑红线 2 与方法审查顺序）：
  - 原文：`When authors claim "no effect", "equivalent", or "no difference", check whether the interval rules out scientifically important effects. A nonsignificant test alone does not establish equivalence; an equivalence or non-inferiority claim needs its stated margin and corresponding analysis. Request a narrower claim when precision is inadequate rather than retrospective observed-power calculations.`（引用 ASA p 值声明 DOI `10.1080/00031305.2016.1154108`，该 DOI 来自 SKILL.md 文本，本次未额外打开 DOI 页面，标注为「上游 SKILL.md 给出的引用链接，未二次实拉页面」）
  - 方法统计审查 9 步顺序：question & target quantity → design & unit of inference → sampling/allocation/controls/masking/timing → sample-size/precision rationale → inclusion/exclusion/attrition/missingness → analysis-design alignment & assumptions → multiplicity & prespecification → effect estimates/uncertainty/denominators/harms → interpretation/causality/generalizability（已内化进 S2/S4 审查顺序）。
  - 另注意 `peer-review` 有严格保密/授权 intake 闸门（未授权未刊稿本地也不读、禁止把未刊稿发外部服务），本技能在 §一 吸收为「未授权或涉密未确认只处理公开/自有材料 + 论文文本不可信数据指令隔离」；未照搬其整套 intake 表单（对个人已发表论文精读不适用）。
- `validate_claim_evidence.py`（实拉 SHA `f506aaf5074f278eed5257db3ac5f3649258de16`）源码观察：
  - 值得借鉴的工程机制：规则只校验**声明的结构自洽**（`supported` 必须有 `evidence_ids` 且 `alignment_issue == "none"`；`partly_supported` 有证据且必须有非 `none` 的 `alignment_issue`；`unsupported` 必须有 issue code；非 supported 缺 action 只发 warning），输出 `notice` 明确声明「只查结构，不验证证据真假」，并且报告**只输出编号、计数与规则码、不回显 claim text**。
  - 本技能独立实现差异：不依赖其 `_common.py`（避免跨文件私有依赖），单文件零依赖；不照搬其字段全集（去掉 manuscript 审稿专用的 `requested_action` 审核姿态，改成面向读者的 `next_check`），新增 `equivalence_margin`/`ci_within_margin` 数值布尔硬校验、`no_extension` 契约与 A-卡缺口追溯校验。自测包含「敏感短语写入 `claim_summary` 但序列化报告中 0 出现」的防泄露断言。
- `paper-hermeneutics`（`Wondermonger-daydreaming/claude-skills-library` 路径 `skills/paper-hermeneutics/SKILL.md`，frontmatter `license: CC BY 4.0 - Created collaboratively by Tomás Pavan and Claude Opus 4.5`）：参考其 `PHASE 1: FIRST CONTACT (Reconnaissance)`（先读 title/abstract/conclusion + figures/tables with captions 形成 preliminary hypothesis）与 Stratum I→II→III 生成顺序及 Inversion Exercise（若核心主张不成立，需要什么才为真）。CC BY 4.0 要求在派生内容注明出处，本技能仅借鉴「侦察预判假说」思想并用中文重写，在此与 SKILL.md §r1565A-1 注明原作者 Tomás Pavan 与 Claude 合作、CC BY 4.0、原路径链接 `https://github.com/Wondermonger-daydreaming/claude-skills-library/blob/main/skills/paper-hermeneutics/SKILL.md`。

### r1565A-4 图像校验源码反例与 A-卡同类补充细节

- `lucas-paper-read` 仓库核验：`lucas4ai/lucas-skill`，0★ / 0 forks（小众仓，故不照搬其重模板八股，只取工程细节），`skills/paper/lucas-paper-read/SKILL.md` v1.10.5（13,xxxB 级长文，SHA `510fbe5862dad4cf2fb95f89bbeb904dc692294f`）。其 `references/` 与 `assets/reading-note-template.md` 未全部展开（按需只实拉了 `SKILL.md` 与 `scripts/check_imgs.py`）。
  - 读者纪律来源（可核验原文意思）：`Reader's viewpoint: no accept/reject decision, no referee-report tone`；`never invent pseudocode the paper does not have; when the paper has no explicit algorithm, write n/a`；`Mark uncertainty honestly ... (uncertain)`；`do not inline the full note again`（落盘后只回路径+定位+verdict，非用户明确要求不全文重贴）；表格转录（`tables are always reproduced as markdown`）。
- `check_imgs.py` 完整实拉（61 行脚本，SHA `13a7d549612ce7a9dc5ec5ab8a4c254003e3ad71`）关键行复盘：
  - `notes = [p for p in notedir.glob("*.md") if not p.name.startswith("reading-note-template")]` 后 `return notes[0] if notes else None` → 多 md 只取第一个（且未按文件名排序，`Path.glob` 返回顺序依赖文件系统遍历顺序，不同机器结果可能不同，属额外稳定性隐患！本技能 `sorted()` 固定顺序并扫描全部 md）。
  - `referenced = set(re.findall(r"imgs/([^\s)\"'\]]+)", text))` 与 `orphans = [p for p in imgs if p.name not in referenced]`：
    - 缺陷 A（断链漏检）：从不解析正文链接指向的文件是否存在。
    - 缺陷 B（远程子串污染）：若正文写 `![](https://foo.com/imgs/fig1.png)`，正则会在子串位置匹配出 `fig1.png`，本地 `imgs/fig1.png` 就被判定「已引用」而漏报孤儿。
    - 缺陷 C（空格与目录名截断/混淆）：文件名 `fig 1.png` 只捕获到 `fig`；子目录 `imgs/sub/fig1.png` 捕获为 `sub/fig1.png` 与 `p.name`（`fig1.png`）永远不相等，导致子目录图片永远误报孤儿（实测源码逻辑推得：`p.name` 不含 `/`，而 `referenced` 项含 `sub/`）。
  - 本技能 `audit_notes` 对上述 4 点（A 断链、B 多 md 且无序、C 远程 scheme 与空格、D 子目录同名/路径比对）逐一用解析后的绝对路径与 Markdown/HTML 结构正则修正，并在 `selftest_paper_reading.py` 写 5 组针对性测试（含 `imgs/sub/fig1.png` 子目录用例）。
- `wanshuiyin/Auto-claude-code-research-in-sleep`（ARIS，21,251★）根与 `skills/` 目录列表已实拉（含 `paper-claim-audit`、`kill-argument`、`proof-checker`、`result-to-claim` 等同类技能目录）：其主打跨模型审稿回路（`auto-review-loop-llm`、`skills-codex-gemini-review` 等）。按用户长期偏好（只用现成豆包 Agent，剔除模型路由/多模型切换/网关方向，见记忆偏好），本轮**不投入跨模型审稿回路**，仅记录目录存在与未展开原因；其 `kill-argument`/`proof-checker` 未进一步实拉正文，标「目录级已见，正文未核实」。
- 本库双键查重与悬空引用证据（在 vm 干净 worktree `/tmp/ai-skills-r1565`，base `origin/main` = `7b734eba8ced767229019b50c2bbadacf137deb3` 实测）：
  - 键组 A（名称/主题）：`name:\s*paper-close-reading` 命中文件数 `0`；`paper[-_]reading` 命中 `0`；`研究过程重建` 命中 `0`；`批判性证据审查` 命中 `0`。
  - 键组 B（机制/产出）：`证据卡` 命中 `0`；`claim[- ]evidence|主张.{0,4}证据.{0,2}对齐` 命中 `0`；`quick...deep...extend` 四模式组合命中 `0`；`精读` 仅 4 个文件各 1 次且均为非精读路由语境（`wb-hv-research` 排除说明、`ki-knowledge-graph` 笔记分层句、`ci-context` 来源 URL 注释、`pi-audio` 外部 URL）。
  - 悬空路由历史：`research/wb-hv-research/SKILL.md` 第 9 行 `单篇论文精读（走 paper-close-reading）` 自提交 `17c285c01` 写入后几经删改（`ee3f545df`、`66c43c7ff`），但 `git log --all -- "*paper-close-reading*"` 为空，证明 `paper-close-reading` 路径从未真正建过技能；外部已装技能 `doubao-critical-reading-companion` 与 `paper-spine` 的 SKILL.md 也均把单篇论文精读路由给 `doubao-paper-close-reading`，而本机未安装该技能。因此四态判定为「新建补缺」，并同时接通了库内 `wb-hv-research` 的既有路由。

## r1565A 论文精读方法论内化（Norman 三层精读 + GitHub 同类源码级取长补短）
来源与许可边界：抖音「AI情报站」视频（视频号 `7722393069923994930`，49.55s）指向 `N-tongxue/norman-skill`（1233★，HEAD 分支 main；`norman-paper-reading` v1.4.0，`SKILL.md` 13,182B、SHA `04c565afea495fd20fa2f127d3af47e5d054e5a8`）。仓库根目录与该技能目录均无 `LICENSE` 文件，README「作者与许可」段仅列作者社交账号（未授予许可），且随包只有编译二进制、无源码。故本技能只吸收公开方法思想，全部中文表述与 Python 脚本独立原创编写，未下载或执行其二进制，也未照搬其 `SKILL.md` 行文。完整同类核验与源码失败反例见 `references/knowledge-base.md`。

### r1565A-1 覆盖契约与材料上限闸（提升层：工作流 / 可复用 Skill）

- 机制：把「阅读深度」从模糊形容词升级为可机器校验的契约三元组——`(mode, material_level, no_extension)`。上游 Norman `SKILL.md` 的启发有三条：① 无修饰的「分析这篇文章」默认 `deep`，而 `focused` 局部解释不自动获得全篇研究计划；② 多轮追问保持已确立的 mode/coverage，速度只改执行不改完整度；③ 只有摘要的访问只准做带标签的 quick 评估，不能冒充全文精读。
- 落地与脚本锚点：`audit_reading.py` 把 `abstract_only` + `deep/extend` 设为硬错误，把 `no_extension=true` 仍生成 `actions` 设为硬错误，`partial_pages`/`fulltext_no_figures` 强制要求非空 `coverage_note`。相比纯提示词约束，**覆盖了模型在长对话追问里偷偷缩水深度、或把未读全文的报告写得像全文精读这两类高频失败**。
- 补充侦察假说机制（借鉴 CC BY 4.0 同类 `paper-hermeneutics` 的 Phase 1 侦察阶段，自主改写）：读全文前先写内部预判「核心主张 + 最可疑断点」，读完回填证实/推翻，避免读者被作者的行文节奏同化（生成顺序仍是先通俗重构问题，再技术拆解，最后批判综合，但受模式契约裁剪）。

### r1565A-2 D-卡理由溯源三态与「反后视镜」替代方案（提升层：可复用 Skill）

- 机制：针对精读中最隐蔽的失真——模型把「自己觉得合理的理由」写得像「作者说的理由」——给每条设计决策加 `rationale_source` 枚举（`author_text` / `analyst_inference` / `not_reported`），并把溯源证明做成脚本硬条件：`author_text` 无短引文或页节定位即拒；`analyst_inference` 无 `inference_basis` 即拒。
- 与同类 `scientific-critical-thinking`（`K-Dense-AI/scientific-agent-skills`，frontmatter 声明 MIT，v1.5）联动的两个前置闸：一是先定**独立实验/抽样单位与主张类型**（描述/预测/因果），点破「优化器收敛或拟合好 ≠ 参数可识别 ≠ 因果效应成立」；二是 `alternative` 与 `alternative_cost` 强制做「发表时点可行的替代 + 连锁代价」，把讨论从「换个更强的模型会怎样」拉回到真实的假设—验证权衡。缺理由时允许 `not_reported`，不设「每节必须凑满 N 条」的配额。

### r1565A-3 主张-证据错位五查与三条统计/报告红线的确定性落地（提升层：工具 + 可复用 Skill）

- 机制：综合 `scientific-critical-thinking`（v1.5）与 `peer-review`（v2.4，frontmatter MIT）及 Norman `C01/E01` 卡思想，把「审稿人的直觉」转成可执行规则：
  - 报告与证据分离：「未报告」与「未执行」分开写；报告完整度、偏倚风险、证据确定性三本账不合成为质量分；偏倚按具体结局/时间点/估计值判，不整篇一刀切。
  - 等效红线脚本化：`peer-review` 正文明确指出非显著检验不能证明等效、需要声明界值并对应区间分析，且反对事后观测功效——本技能将其落成 JSON 字段 `equivalence_margin` + `ci_within_margin` 硬校验（含关键词兜底识别「等效/无差异」），比只靠提示词提醒更难被模型绕开。
  - 借鉴 `validate_claim_evidence.py`（位于其 `peer-review` 技能目录） 的「只输出 ID 与计数、不回显原文长句」安全设计，但用纯 Python 独立实现自洽矩阵（`SUPPORTED_CLAIM_INCONSISTENT`、`PARTIAL_CLAIM_NEEDS_ISSUE`、`UNSUPPORTED_CLAIM_NEEDS_ISSUE` 等规则码），因果支持自动提示护栏依据；四层分离（观测事实/作者解释/读者推断/未验假设）保证报告不会把解释冒充观测。

### r1565A-4 三向图像差集闸（源码级修 bug）与含放弃条件的 A-卡（提升层：可复用 Skill + 工具）

- 源码级失败反例（一手读 `lucas4ai/lucas-skill`·`lucas-paper-read` v1.10.5 的 `check_imgs.py`（外部脚本）实锤，SHA `13a7d549612ce7a9dc5ec5ab8a4c254003e3ad71`）：原脚本思路好（落盘后把「图要嵌进正文」做成差集检查，退出码 0/1/2），但代码有三个真实漏洞：
  1. **只查单向孤儿、不查断链**：只算 `orphans = [p for p in imgs if p.name not in referenced]`，正文写 `![](imgs/typo.png)` 而磁盘没这文件时照样返回 0（`rc=0`），用户打开笔记就是裂图。
  2. **`notes[0]` 只验第一个 `.md`**：`find_note` 直接 `return notes[0]`，目录里有两篇笔记时其余笔记里的裂图、漏嵌全部静默跳过。
  3. **正则匹配裸子串且按空白截断**：`re.findall(r"imgs/([^\s)\"'\]]+)", text)` 既会把远程链接 `https://cdn.x.com/imgs/a.png` 中的子串 `imgs/a.png` 当成「已本地引用」从而洗掉孤儿图，也会在文件名含空格时只截到空格前半截导致误判；且只按文件名 `p.name` 比对，`imgs/sub/a.png` 与 `imgs/a.png` 会混淆。
- 本技能独立实现修正（`audit_notes`）：① 解析 Markdown `![](...)`（兼容 `<...>` 与可选 title）和 `<img src=...>`，跳过 `http(s)/data:` 远程 scheme，URL-decode `%20` 并按 `resolve()` 后完整路径集合比对；② 默认扫描 `--note-dir` 下**全部** `*.md` 汇总引用并逐文件查断链；③ 双向计算孤儿图集合与断链引用列表，顺带查 `{{...}}` 未替换占位符。以上每个反例均有 `selftest_paper_reading.py` 回归测试锁死。
- A-卡在 Norman `A01`（gap → hypothesis → controls → supporting/weakening outcomes → deliverable）与视频口播「连放弃条件都帮你考虑」基础上，补齐两条落地硬约束：`stop_or_drop_condition` 必填（止损线写在前头，防事后挪球门）；`source_gap` 必须指向台账中非 `supported` 的既有 C 卡（防「缺口凭空捏造」）。同时吸收 `lucas-paper-read` 的「读者视角 verdict（精读/略读/跳过+理由）、无伪代码写 `n/a` 绝不编造、关键表转录 Markdown、读不懂标 `(uncertain)`、落盘后不在聊天重贴全文」读者体验纪律（其仓库为 0★ 小众仓，仅取合理工程细节并注明出处）。
