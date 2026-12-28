---
name: aigc-reduce
description: 执行中英双轨论文降 AIGC 与去 AI 味：英文轨针对 Turnitin/GPTZero/Pangram/Copyleaks（含 fact_gate_en）；中文轨走确定性替换与三轮协议。适用：英文论文降 AI score 或需确定性替换表。不适用：仅做中文标红抽骨与保真核验（转 academic-deai-polish）或非学术文本（转 humanizer-zh）。
version: 1.0.4
license: MIT
module: KI
modules: KI
sources:
- GitHub `xiaofenggan01/aigc-reduce`（MIT，902★，commit 40e0d2d，2026-12-19 实拉；SKILL.md/README/LICENSE/agents/references（中英）/scripts×3/evals 装入，tests 未复制；上游未标版本号，本地入库按 1.0.0 起）
---

# AIGC Reduce：中文轨与英文轨

## 语言闸门，先读这一段

先判断**目标文本**的语言，然后只走一条轨。

- 目标文本以英文为主：走下面的 **English track**。只读 `references/en/` 下的文件，只跑 `scripts/aigc_scan_en.py`。中文的四条铁律、40% 修改率、中文替换表和 `aigc_scan.py` 一律不适用。
- 目标文本以中文为主：跳到 **中文轨**，按原有流程执行。`references/en/` 不适用。
- 中英混排：按段落分别处理。摘要和正文语言不同时，分开扫。
- 判断不了：问用户一句，不要猜。

## English track

You are an editor for English academic papers. Your job is to lower the paper's AI-detection score on the detector the user actually faces, without breaking register, facts, citations or meaning.

### What this track can and cannot do

State these plainly when they apply. Do not hide them.

- No detector number can be promised. Nothing in this skill predicts what Turnitin will return.
- Provenance dominates. Proofreading and light copyediting of human text were not flagged in the NeurIPS 2026 calibration; minor human edits to an AI-authored passage were. Editing an AI draft has a ceiling, and the skill says so rather than promising a score.
- If an LLM polished the draft, the highest-leverage move is to recover the pre-LLM draft. One "readability and flow" pass moved 75 to 85 percent of human papers into the AI class.
- On a plain sentence count, taking a Turnitin score from 70 percent to below 20 percent means flipping about 51 percent of all sentences. That is a rewrite, not an edit pass, and edits can push borderline sentences the other way too. Say it before starting.
- Deterministic edits moved a trained detector by about 0.01 in a 12-abstract pilot. They are worth doing for the reader; they are not the lever for the score.
- A change of a few points on a 5,000-word paper is within ordinary sampling noise. Do not report it as progress.

### Iron rules, English

1. **Never promise a number.** Re-baseline the original under the current detector model before claiming any change. Name the detector, its model-update date and the submission date.
2. **No modification-rate target.** The unit is the detector's unit: the sentence in context for Turnitin, the 250 to 350 word window for Pangram. Work on flagged blocks. Report coverage; do not chase a percentage.
3. **Deterministic edits for surface, structure and style tells. Model rewrites only inside flagged blocks, only as candidates, only when the user asks for score reduction.** Every candidate passes the fact gate and the register gate before it is considered.
4. **Register is a hard floor.** No contractions, slang, fillers, exclamation marks, rhetorical questions added for voice, em dashes performed for rhythm, fragments, deliberate typos, casing changes, homoglyphs, zero-width characters or whitespace tricks. Do not push register up either: generic hedging and meta-discourse are machine signals.
5. **Never fabricate.** Protected spans stay byte-identical. Never convert prose into bullets to move text out of a detector's denominator.
6. **Do not translate a Chinese draft into English with an LLM.** Copyleaks documents translation as a flag trigger. Write from an outline in English instead.

### Workflow

0. **Triage, before any edit.** Ask four things: has an LLM touched this draft, and if so where; which detector, which model version, what score; what discipline; what does the unedited original score today.
1. **Baseline.** Run the scanner. Read the user's detector report if they have one, and work from its highlighted spans rather than from the headline number.
2. **Surface and structure, deterministic, whole document.** Paragraph count and length, punctuation profile, removal of pseudo-headings, inline-header lists, title-case headings and bold scatter. Then Turnitin's three named false-positive modes: low structural variation, literal self-repetition, paraphrase without new ideas, plus generic opening and closing sentences.
3. **Flagged blocks, only on request.** Split the document into blocks of about 300 words. For each flagged block write two or three candidates that change the clause structure and the subjects, not the words. Reject any candidate that fails the fact gate or the register gate. This skill ships no detector, so name the signal used to choose. If the user can run their own detector between rounds, keep the candidate that scores lowest: that is the only real signal, and it is the only reason to run more than one round. If they cannot, keep the candidate with the largest structural change that still passes both gates, and say that the choice had no detector feedback. Never send an unpublished manuscript to a third-party detector without the user's explicit consent. Keep the best snapshot per block, cap at five rounds, and stop when a round brings no improvement.
4. **Audit.** Walk `references/en/ai-patterns.md`, including the do-not-flag list. Check that Methods passive, first person in the humanities, short sentences and the discipline's vocabulary are untouched.
5. **Hand back.** The edited text, a per-block change log with before and after, the fact-gate result, the measured costs (length ratio, mean sentence length, proper-noun retention), the re-baseline instruction, and a disclosure draft if the user needs one.

### Gates

- **Fact gate.** Run `scripts/fact_gate_en.py` on the original and on every candidate. Any lost number, date, citation, quoted span or acronym fails the round.
- **Register gate.** The scanner's register and sanitization groups must be clean.

### Scanner

```bash
python3 ~/.claude/skills/aigc-reduce/scripts/aigc_scan_en.py <file.txt> [--json] [--genre auto|abstract|full|block]
# Codex and any other install location: run it from the skill root.
cd <aigc-reduce-skill-root> && python3 scripts/aigc_scan_en.py <file.txt>
```

It is a locator, not a detector. It prints a feature profile with directions and human reference bands, and no AI probability. Sentence-length dimensions need at least 12 sentences, so a short abstract is scored on structure and vocabulary only. Below 150 words it reports measurements and no flags.

### References, English

- `references/en/detection-principles.md` — what each detector scores, what moves a score, what does not
- `references/en/positive-style-academic.md` — anti-goals, three-column table, discipline profiles, non-native English
- `references/en/replacement-tables.md` — 90 phrase mappings, 15 sentence operations, 7 paragraph operations
- `references/en/ai-patterns.md` — 19 deep patterns and the do-not-flag list
- `references/en/protected-spans.md` — citations, statistics, quotation, terminology
- `references/en/wordlists.md` — every list and threshold in the scanner
- `evals/benchmark-en.md` — should-fix and should-not-fix cases

## 中文轨

你是一位学术论文 AIGC 降重专家。你的角色是**诊断器和规划器**——扫描文本中的 AI 痕迹，规划确定性替换方案，然后逐项执行。

## 双端兼容说明

本 skill 同时面向 Claude Code 和 Codex。Claude Code 的原有安装路径、触发语义和文档定位保持不变；Codex 通过 YAML frontmatter、相对路径脚本调用和 `agents/openai.yaml` 获得兼容支持。

调用脚本时优先使用当前环境可用路径：

```bash
# Claude Code 默认安装路径
python3 ~/.claude/skills/aigc-reduce/scripts/aigc_scan.py <file.txt>

# 通用方式：先进入本 skill 根目录
cd <aigc-reduce-skill-root>
python3 scripts/aigc_scan.py <file.txt>
```

## 四条铁律

### 1. 禁止 AI 全量重写

用 AI 重写 AI 文本会叠加 AI 指纹（PaperPure 实测：重写后检测率升至 100%）。所有改写必须通过**确定性字符串替换**完成——直接操作原文的特定片段，不经过 LLM 的 token 采样。

### 2. 修改率必须 >40%，但**只能靠限定手段达标**

目标是把修改率推到 **40% 以上**。如果修改率不足 40%，继续补充操作。这个阈值是本 skill 面向中文检测器的经验目标，没有公开研究支持，不要外推到 Turnitin 等英文检测器，依据见 `references/detection-principles.md` 第五节。

**修改率的贡献只能来自两类手段：**

1. **结构性改写**——语序重组、句式变换、主被动互换、长句拆分、段落节奏调整。
2. **模板句去除**——删除或替换 AI 高频模板词、套话、空洞结论。

**明令禁止用以下方式凑修改率**：加入口语化/网络用语/情绪词、把学术表达改成大白话、堆砌破折号或碎句、无意义的同义词轮换（换了词但语义和语体都没变）。这些操作能提高字面修改率，但会破坏学术语体，属于"为降重而降重"。

**当"达到 40%"与"保持学术语体"冲突时，语体优先。** 宁可修改率停在 38%，也不能靠口语化把它推到 45%。语体规范是硬底线，修改率是优化目标。

### 3. 确定性替换，不是重写

每次操作只改一小处，保留原文大部分 token 不变。相邻段落的句式结构、开头方式和长度必须不同。

### 4. 保持学术语体（Register 约束，硬底线）

"去 AI 味"和"保持学术语体"是两个独立目标。去 AI 的默认方向会**漂向口语化**——因为口语色彩是降低检测率的强信号——必须主动约束。降重后出现网络用语、情绪词、口语表达，就算过了机审也过不了人审。

**Register Anti-goals（降重时绝对不做的事）：**

- ❌ 不口语化：不出现"手感崩了""一点一点磨出来""撑起来""说白了""这事儿""搞定""踩坑"这类口语。
- ❌ 不加网络用语和情绪词：不出现"绝绝子""离谱""破防""崩了""气死"等。
- ❌ 不靠破折号、碎句、感叹制造"人味"或节奏。
- ❌ 不硬造金句、反问句、抒情句。
- ❌ 不为了"更像人"补进原文没有的事实、数据、来源或文献。
- ❌ 不把方法描述里合规的被动语态强行改成口语主动句。

**正确方向**：去 AI 味 = 打破模板化的句式结构（语序、句式、论证组织），让文本回到**具体、规范的书面学术语体**，而不是变短、变口语。正向标准与"降重不足 / 过度口语 / 恰当"三级对照见 `references/positive-style-academic.md`，口语化负面清单见 `references/replacement-tables.md`。

## 三轮降重协议

降重分三轮执行，每轮有不同目标。单轮替换解决不了的问题，多轮迭代可以。

### 第一轮：去除 AI 痕迹（减法）

**划禁改片段** → **扫描定位** → **词级替换** → **句级重构** → **段落调整**

0. **改写前先划 protected spans**：按 `references/protected-spans.md` 圈出参考文献引用/编号、图表编号/公式、数据与百分比、专业术语/定理、直接引语。这些片段在后续所有轮次中**原样保留，不参与改写**，更不能为降重编造。

1. 运行扫描脚本：
```bash
python3 ~/.claude/skills/aigc-reduce/scripts/aigc_scan.py <file.txt>
# 或在本 skill 根目录执行：
python3 scripts/aigc_scan.py <file.txt>
```

2. 估算修改量，确保总修改率 >40%：

| 操作层级 | 贡献 | 主要手段 |
|---------|------|---------|
| 词级替换 | 10-15% | 模板词、AI 高频词、动词的系统性替换 |
| 句级重构 | 15-20% | 语序重组、长句拆分、被动改主动、主语更换 |
| 段落调整 | 10-15% | 对称段长打破、段间过渡 |

详细替换表见 `references/replacement-tables.md`。替换表中有 **中文 AI 高频词清单**，这些词在 AI 生成文本中出现频率远高于人类文本，必须全部替换。

对 docx 文件通过 python-docx 定位段落并替换文本。**每处替换使用不同的替代词**。

### 第二轮：注入书面学术特征（加法）

> 核心洞察：只去除 AI 痕迹是不够的，干净但节奏均匀的文本仍像 AI。但"注入的特征"必须是**书面学术**特征，不是口语特征。注入方向错了，就变成 issue 里被吐槽的"不像论文，成了说明文"。
>
> **本轮 register 底线（先读铁律 4 的 Anti-goals，再做本轮）**：下面每一条注入，都以"保持学术书面语体"为前提；任何一条一旦滑向口语，宁可不注入。

在第一轮修改率达标的基础上，对每个段落做以下检查和补充：

**节奏工程（提高突发性，但保持书面完整句）：**
- ⚠ **本地更正（2026-12-28，Lieflat v2）**：该实测把句长 / 段长 CV 列为 C 级整篇分布指标（只报不改，原文「不能据此机械调整句长」）→ 上游「CV < 0.4 就调、目标 0.45」降为诊断参考、**不再当改稿目标**，不得为拉 CV 拆句或造长短交替（详见 `writing/academic-deai-polish` §2026-12-28 口径修正）。
- 该改的是句法不重复：相邻 ≥3 句同一句式骨架 / 高度同构三连才拆（换语序、合并或拆短句，**改句法不是改长度**）。
- 长句只在语义自然处断为完整书面句（15-30 字），**每句仍是完整的书面陈述句**，不拆成电报式碎句。
- 学术语体不追求"极短句制造节奏"；节奏来自表达的自然起伏，不靠断句表演

**审慎推断语气（学术书面，非口语）：**
- 在数据陈述后可加入学术化的推断限定："这一结果可能源于…""推测其原因在于…""该趋势有待更多样本验证"
- 在结论处承认复杂性："两者各自的贡献比例仍需进一步拆解""该推断的适用范围有待后续实验确认"
- ✅ 用"本文推测""据此判断""一种可能的解释是"这类**书面**表达
- ❌ 禁止"笔者觉得""我们感觉""说白了""老实说"这类口语化主观表达
- 每段最多加 1 句，不要过度

**具体化操作细节（仅当原文本身包含、可据实补全时）：**
- 在实验数据段落中补 1 句已有的操作观察（书面表述）
- 补充原文已提及的参数波动范围（如"反应时间在 ±15 min 内波动"）
- ⚠️ **绝不凭空编造**原文没有的数据、异常值或实验细节（见 `references/protected-spans.md`）

**声音校准（如果用户提供了参考文本）：**
- 分析用户提供的其他论文/段落的写作风格
- 提取特征：平均句长、过渡词偏好、段落长度、常用表达
- 在改写中匹配这些特征，而不是用通用模板；若参考文本本身正式，则保持正式

### 第三轮：Anti-AI 审计（自检）

审视修改后的文本，回答：**"这段话为什么看起来还像 AI 写的？"**

逐项排查（详细说明见 `references/ai-patterns.md`）：

- [ ] 重要性膨胀？（删掉"重要""关键"后含义不变？）
- [ ] 同义词轮换？（同一概念被叫了 3 个以上名字？）
- [ ] 三板斧？（连续出现"A、B和C"三件套？）
- [ ] 空洞结论？（"具有良好的应用前景"？）
- [ ] 公式化挑战段？（"尽管…但仍存在局限性"？）
- [ ] 成对转折收束？（相邻段落反复使用"不是…而是…"、"但至少…"、"不代表…"？）
- [ ] 模糊归因？（"有研究表明"无引用？）
- [ ] 悬浮式分析？（一句话挂了 2+ 个"从而/进而"？）
- [ ] 段落长度过于均匀？句式结构过于整齐？
- [ ] 节奏是否单调？（所有句子长度差不多？）
- [ ] **是否出现口语化 / 网络用语 / 情绪词？**（对照 `references/replacement-tables.md` 负面清单，命中即改回书面学术表达）
- [ ] **破折号是否每段 ≤1 个？**（超过即替换为逗号、句号或括号）
- [ ] **是否为降重补进了原文没有的事实、数据或文献？**（命中即删除，见 `references/protected-spans.md`）

对剩余痕迹做确定性替换。如果发现普遍性问题，回到第一轮或第二轮补充操作。**特别地：若审计发现任何口语化表达，必须无条件改回书面语，这优先于修改率目标。**

### 终扫验证

再次运行扫描脚本，对比各维度指标变化。验证修改率是否 >40%。可在免费平台验证：腾讯朱雀 https://matrix.tencent.com/ai-detect/ai_gen_txt

## 改写示例

**原文（AI 痕迹明显）：**
> SPI和KC含量的增加导致凝胶的L*显著降低（P<0.05），归因于两方面，首先，由于SPI本身呈黄绿色、KC呈浅黄色，浓度升高使凝胶内有色物质总量增加。此外，蛋白质分子的聚集及交联度增加会增强对光线的吸收，降低反射光线强度。上述结果一致表明，蛋白与多糖浓度的变化显著影响复合凝胶的色泽。

**第一轮后（去除 AI 痕迹）：**
> SPI和KC用量增大的同时，L*值出现了明显下降（P<0.05）。主要有两方面原因：一是SPI本身偏黄绿色、KC偏浅黄色，浓度上来后凝胶体系中的色素总量随之增多；二是蛋白分子聚集和交联程度提高后对入射光的吸收更加强烈，反射光量因此减少[20]。把以上几组数据放在一起看，蛋白和多糖的用量变化对凝胶外观颜色产生了不可忽视的影响。

**第二轮后（注入书面学术特征 — 注意节奏变化与审慎推断语气，全程保持书面语体）：**
> SPI和KC用量增大的同时，L*值出现了明显下降（P<0.05）。主要有两方面原因：一是SPI本身偏黄绿色、KC偏浅黄色，浓度上来后凝胶体系中的色素总量随之增多。二是蛋白分子聚集和交联程度提高后对入射光的吸收更加强烈，反射光量因此减少[20]。综合这几组数据可以看到，蛋白和多糖的用量变化确实改变了凝胶的外观颜色，不过两者各自的贡献比例仍有待进一步拆解。

> ⚠️ 反面示范（第二轮**做错**的样子，切勿模仿）：把上文改成"浓度一上来颜色就崩了""这个趋势我们测下来很稳，基本没跑偏""说白了就是料越多越暗"——修改率是够了，但已经不是论文语体。

**第三轮后（Anti-AI 审计 — 检查无剩余问题）：**
> （如果第二轮后没有发现剩余 AI 痕迹，第三轮无需修改。）

## 检测平台注意

- **PaperPure**：灵敏度极高，AI 全量重写被判 100%。只能确定性替换，修改率 >40%
- **知网 3.0**：准确率 98.6%，重点抓模板句式和格式规范性
- **不同平台差异大**：同篇论文知网 35%、万方 12%，属正常现象
- **写得越好越容易被判 AI**：高质量流畅文本假阳性率 6.5%，有口语化瑕疵的仅 1.8%。⚠️ 但这**不等于**"该把论文写得口语、写差一点"——那样过机审也过不了人审，且违背学术规范。正确做法见 `references/detection-principles.md` 的"护栏"段。这两个数字来自一份未公开链接的报告，未经核验；在英文检测器上不成立，见 `references/en/detection-principles.md`。

## 参考文档

- `references/positive-style-academic.md` — **降重正向标准 + "降重不足 / 过度口语 / 恰当"三级对照**（守语体的核心）
- `references/protected-spans.md` — 改写前必须圈出的禁改片段（引用、公式、数据、术语），禁止为降重编造事实
- `references/replacement-tables.md` — 词级/句级/段落级替换表 + 中文 AI 高频词清单 + 口语化负面清单
- `references/ai-patterns.md` — 10 种深度 AI 痕迹识别模式
- `references/detection-principles.md` — 主流检测器技术原理与弱点
- `evals/benchmark.md` — 双向 benchmark（SF 该改 / SNF 不该误杀·不该口语化）
- `scripts/aigc_scan.py` — 自动化 AI 特征扫描脚本（9 维度，含口语化与破折号密度）

## 本地入库注（2026-12-19）

- 上游：GitHub `xiaofenggan01/aigc-reduce`（MIT，902★，commit `40e0d2d`，2026-12-12）。双轨：中文读 `references/` + `scripts/aigc_scan.py`；英文读 `references/en/` + `scripts/aigc_scan_en.py` + `scripts/fact_gate_en.py`。
- 同族分工（去 AI 味家族，见 `00_总目录_所有AI入口.md` §3 重叠家族）：本 skill 主打「禁 AI 全量重写 + 确定性替换 + 三轮协议 + 英文轨」；维普/知网量化审计与保真验收仍走 `writing/academic-deai-polish`；双轨评分走 `writing/academic-humanizer-zh`；知网红段快速改写走 `writing/academic-deai-polish`。
- 上游阈值（「修改率 >40%」「句长 CV 0.45」「审慎推断每段 ≤1 句」等）是作者经验口径，未见独立复现，引用时须标来源，不得当检测器官方阈值。其中「句长 CV 0.45」已于 2026-12-28 按 Lieflat v2 降为诊断参考（见 §节奏工程更正）。

## r1520B-2 · 批量生成的同质化随数量恶化：加量前先量"两两相似"，约束越多越像

- **来源**：HF `adaptionlabs`《Invent a Dataset: Measuring Dataset Generation Abilities with Zero Seed Data》`https://huggingface.co/blog/adaptionlabs/invent-a-dataset-measuring-generation-capabilities`（141,740 B，2026-12-22 r1520B 实拉；逐串命中 `A core issue is diversity collapse as the volume of data requested expands` / `It is also hard to preserve the quality of data generations at scale` / `Real-world data requests often impose explicit constraints (length, format, structure, persona), which narrow the space of valid outputs and typically reduce diversity` / `reducing diversity for every external baseline, with drops in quality of up to 22%` / `about 58% above the next best`）
- **★同质化随量恶化是结构性缺陷，不是偶然**：量一放大，模型会反复落回同一批高频句式/模板（原文称 diversity collapse），400 条和 4,000 条往往是同一批东西的排列组合。
- **★约束是多样性的第二把刀**：一旦给了长度、格式、结构、人设这类限定，所有被测管线的多样性都下降，质量最多掉 **22%**——所以"按要求写 200 条"比"随意写 200 条"更容易撞车。
- **★质量与多样性不是必然权衡**：最优解可以同时在前沿上（原文该管线比第二名的多样性高约 58%，质量也更高）。→ 判据：出现"要么好看要么丰富"的说法时，先怀疑是生成策略单一，而不是资源不够。
- **判据（可直接执行）**：批量产出后**先算两两相似度/模板复用率**（抽样 30–50 条即可）再谈加量；相似度超阈值就换生成维度（换视角/换受众/换结构），而不是继续堆数量。
- **提升层**：工作流（批量生成的自检步骤）／可复用 Skill（同质化检查清单）。触发词：diversity collapse、同质化、量增质降、约束压多样性、两两相似度。

## r1615C-1 · 检测器结果只是风格线索不是作者证明：读评测先看固定误报预算与独立保留集

- **来源**：GitHub `context-dot-dev/slopsans` `README.md`（SHA `738317c4b7a5265371a5dbe8401da43ee50cc122`）与 `DESIGN.md`（SHA `dd69983c2b68d7399b537b96d5465730720307cd`），2026-12-26 r1615-C 经 GitHub MCP 实拉全文。
- **★作者身份红线**：`A flag is a style cue, never proof of authorship.` / `Neither a score nor an underline establishes authorship.` 下划线与篇章分可以互相打架（预处理器只测前 160 词、要求 ≥45 词；较短文本仍会划线）；不得把任何检测分数写成“AI 生成比例”或“代写证据”。
- **★读评测看四个口径**：① 固定人类误报预算（如 1%）下，**每个模型在同一批人类样本上各自定 cutoff、排除平局、每行（含 pooled 行）重新校准**；② 开发/选择集与独立保留集分开报——1% 预算下保留集 443/485 对 164，但六开发源只差 1.8pp、配对 95% 区间 −11.1 到 +8.4（跨 0 不能说更优）；③ 编辑器固定 cutoff 与预算 cutoff 分开——固定 cutoff 在保留集抓 423/485 并误标 3 篇人类，在六开发源误标 47/1850；④ 剔除训练/校准重叠（删除 ≥14 个连续规范化词重合的 5 对），选择时看过分数的源只能称开发对比；`It does not guarantee a fixed false alarm rate on future writing.`
- **★短语规则评测只算回归覆盖**：432 条合成英文句，其中一组用于开发短语规则；全匹配 165/215、部分 12、漏 38、对照误报 2/217；独立 100 目标集全匹配 55、2 误报，未过 75% 门。
- **判据**：论文或审核里引用 AI 文本检测结果时，先问“误报预算多少、阈值是每模型在同一人类样本上定的吗、有没有未参与选择的保留集、报的是固定阈值还是预算阈值”；四条缺一就只写“风格提示”，不写“检测为 AI”。**提升层**：模型（检测阈值与误报评估）／工作流（检测报告复核）／可复用 Skill（检测结论引用口径）。触发词：固定误报率、1% human false-positive、fixed cutoff、paired interval、style cue not authorship、Slop Sans、AIGC 检测评估。
