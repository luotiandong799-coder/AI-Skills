---
name: thesis-logic
description: 审查并强化本硕博论文的逻辑完整性、章节衔接、跨章实质复用、证据-主张对齐及反防御性写作（合并 thesis-logic：识别 D1-D14 免责句/限定语堆叠/弱结果开脱，按发布会原则组织主线）。适用：导师批「逻辑简单/论证跳跃/段落接不上/结论强于证据/太虚太心虚」或投前清理示弱语言。不适用：知网/维普 AIGC 检测降率改写（转 academic-deai-polish）或参考文献真伪核查（转 citation-fabrication-guard）。
license: MIT
version: 2.2.0
module: KI
modules: KI
sources:
- GitHub `YongxuJin/graduate-skills`（MIT，3★，commit 1ae5dcf，2026-12-19 实拉，上游 v2.0.0；本地改名 thesis-logic；SKILL.md/LICENSE/README/agents/references/examples/scripts 装入，docs/.github/CHANGELOG 未复制）
metadata:
  version: 2.0.0
  short-description: Thesis logic, chapter continuity and precise expression
---

# 论文逻辑与章节衔接（thesis-logic）

审计并提升本硕博论文的逻辑完整性、段落/章节衔接、跨章实质复用与证据-主张对齐，以有证据的具体表述替换空泛概括。

Help authors produce logically complete, connected and precise academic prose. Establish what each
section must contribute, connect it to available evidence and neighboring chapters, and replace
empty generality with specific, supported relationships. Preserve the author's scientific judgment,
current task, language and institution requirements.

The core workflow works independently. Academic Research Skills, Scientific Agent Skills and Nature
Skills are optional, separately installed adapters. Read only the applicable modules when needed;
see [skill coordination](references/skill-coordination.md).

## Match the requested scope

- **Local polishing:** preserve facts, claim strength, terminology and citations; repair the named wording.
- **Merging:** consolidate repeated arguments, preserve necessary evidence and reconcile citation numbering.
- **Chapter drafting or expansion:** establish the section's role, integrate sources by question or mechanism,
  and obtain evidence needed for new claims.
- **Logic or whole-thesis review:** inspect the actual available chapters and trace dependencies, gaps,
  contradictions and substantive reuse.

Complete authorized, adequately specified work without adding an outline-approval stage. Ask only
when a missing decision materially changes meaning, required output or authority. Continue independent
work while that decision is pending. Do not turn a paragraph edit into a full research pipeline.

## Read project context and calibrate the thesis

Read `.graduate-skills/context.json` when present; otherwise use the legacy
`.graduated-skills/context.json`. Reuse supplied chapter maps, source records, terminology and accepted
lessons. The current user instruction overrides stale project defaults. A filename such as "final"
does not establish author approval.

Identify degree level, discipline, school requirements and chapter purpose only to the extent they
matter now. Calibrate depth and contribution expectations to the actual program; do not impose a
new theory, empirical experiment or journal-scale novelty on every thesis. Accuracy and evidence
standards apply to undergraduate, master's and doctoral work alike.

Follow the author's requested language. Do not translate Chinese prose merely because an optional
adapter labels its language module `zh-to-en`. Source counts, publication dates, journal profiles,
citation styles and output formats come from the current task or project, not a universal quota.

## Build the logical connection before polishing

For substantial chapter work, identify:

1. the question and role of the current section;
2. the concepts, findings or assumptions it receives;
3. the evidence and reasoning it contributes;
4. the propositions it establishes or leaves qualified;
5. what the following section needs from those propositions.

Use this map to detect missing premises, circular justification, incompatible comparisons and
conclusions stronger than their support. A transition word cannot replace a missing logical link.
Repair the relationship, reorder the content, qualify the inference or identify the evidence gap.
See [thesis logic](references/thesis-logic.md) for degree calibration and chapter-interface checks.

Give each paragraph a discernible job. Organize reviews by questions, mechanisms, comparisons or
debates rather than a sequence of author summaries. Keep a representative example when it establishes
a condition, mechanism or disagreement; compress interchangeable cases and repeated caveats.

## Check substantive reuse across chapters

Shared high-level conclusions and necessary definitions may recur. Compare specific concepts, cases,
datasets, methods, conditions, findings and interpretations to determine whether a passage adds substance.
Changing wording or replacing a citation does not make the same detailed description new.

- Compress an already developed case into the premise needed here, or cross-reference it.
- Retain a necessary bridge and the citation that supports it.
- Use another finding from the same paper only when actually read and relevant to this section.
- Separate previously used material from genuinely new evidence when the task requires new references.
- State the coverage of the comparison; do not claim to have checked unavailable chapters.

Literal-overlap flags are review candidates, not a plagiarism score or certificate of originality.
Keep the chapter-to-proposition-to-source relationship in project records when useful.

## Replace general wording with supported specificity

Name the object or concept, the relationship or process, relevant conditions, supporting evidence and
material boundary. Apply the elements the discipline and claim require; do not force numbers,
instruments or experimental groups into every sentence.

Distinguish an observation, association, intervention effect, model estimate, interpretation and
recommendation. Explain what a method measures and how far that result supports the conclusion.
Delete unsupported generic judgments and redundant explanation; preserve meaningful high-level concepts.

Never invent a detail to make prose sound precise. When information is absent, identify the missing
fact, retrieve the needed evidence within scope or keep an explicit working placeholder. Use
[precise expression](references/precise-expression.md) for cross-disciplinary examples and repairs.

## Verify evidence at its actual level

Follow the author's source policy and disciplinary standards. Record any requested eligibility route,
edition and provenance separately. Journal prestige, JCR Q1, CAS categories, Nature branding and Nature
Index membership are different attributes; none proves that a paper supports a particular claim.

- Prefer primary sources for their own findings; attribute a review's synthesis as a synthesis.
- Distinguish full-text reading, relevant-section reading, original abstract and metadata-only discovery.
- Record the system or conceptual scope, evidence type, comparison, endpoint and important unmeasured outcomes.
- Preserve assumptions, units, denominators, versions and temporal scope when they affect interpretation.
- An abstract supports what it reports, not unreported details. A title or DOI is not empirical evidence.
- Verify reference identity and fields; retain unresolved access or metadata conflicts as visible gaps.
- Deduplicate actual adopted references by DOI/title/version relationships; raw search hits are not all
  previously cited works or proof of comprehensive coverage.

Do not fabricate or pad a bibliography. Failure to obtain a source is not evidence that no research
exists. If a load-bearing source is unavailable, narrow the affected claim and continue independent
work. See [evidence and novelty](references/evidence-and-novelty.md).

## Revise and learn within scope

Make targeted changes and keep unaffected text stable. Recheck terms, claims, citations and downstream
connections affected by the edit rather than repeating an unchanged whole-project audit.

Read author-confirmed project lessons when relevant. Record explicit corrections and accepted targeted
edits with their rationale, conditions and scope. Acceptance of a draft does not establish that every
scientific assertion is verified or authorize a universal rule. See
[feedback learning](references/feedback-learning.md).

Learning here means traceable project records, not model-weight training or autonomous background
rewrites. Apply already authorized lessons without asking for the same permission again. Generalize
across projects or update installed/global skills only within the owner's actual authorization.

## Use tools and adapters proportionately

Read the selected adapter's real instructions and apply the current user's scope over its defaults.
Use host-supported tools, models and formats; do not assume credentials, dependencies or unavailable
services exist. State which adapters were actually used and their contribution.

Offline helpers can inspect declared chapter maps, citation inventories, literal overlap or candidate
vague wording. They cannot certify semantic coherence, source truth or publication readiness. Keep
machine checks distinct from reading and academic judgment. See
[project context and audit](references/project-context-and-audit.md).

## Deliver the requested result

Provide the complete requested prose or actionable review, nearby citations and a consistent reference
list when applicable. Briefly state material changes, actual reading/comparison scope and remaining
uncertainty. Include an outline, issue table or evidence map only when requested or useful to review a
consequential structural change.

Keep manuscripts, source libraries and project lessons in the author's project. Respect the requested
file type and school format. Read authorized libraries without modifying or importing records unless
asked. This writing workflow grants no standing permission for publication, account changes or other
external actions.


## 本地入库注（2026-12-19）

- 上游：GitHub `YongxuJin/graduate-skills`（MIT，3★，上游版本 2.0.0，commit `1ae5dcf`，2026-12-14）。本地目录与 name 改为 `thesis-logic`，正文未改，仅补 frontmatter 字段与本注。
- 定位：**论文语言逻辑 / 章节衔接 / 精确表达**，对症「语言逻辑太简单、论证跳跃、段与段接不上」。
- 用法：`python scripts/thesis_review.py outline|precision|learn ...` 与 `python scripts/graduate_audit.py doctor|inventory|check ...`（离线辅助，只出候选提示，不证明语义连贯/来源真实；机器检查与人工阅读分开写结论）。
- 姊妹技能：去 AI 味量化审计 → `writing/academic-deai-polish`；中英双轨扫描与三轮协议 → `writing/academic-deai-polish`。

## 反防御性写作句级审计与「发布会原则」叙事重构（合并自 writing/defensive-writing-audit v1.1.1）

- **三问定性与 P1/P2 概率判据**：逐句问「① 删了是否致误解？② 是否报告真实支持条件/局限？③ 是否只为替假想审稿人预防回辩？」——区分**必要限定**（保留，全文只放方法/局限说一次）与**防御性示弱**（D1 预防回辩、D2 重复非主张、D3 限定语三层堆叠、D4 替弱结果开脱、D10 促销空词、D11 AI 总结套话等 14 类，逐句改为「结论 → 证据 → 一句正面边界」）。
- **篇级「发布会原则」**：论文围绕最强真实优势组织，不写成实验流水账；不占优指标不设为主赛场（按不理想材料 7 级顺序：删无关 → 缩主张 → 换更显真实价值的评价维度 → 有据解释为权衡 → 重组实验 → 重定义故事 → 最后才在局限做必要说明，**严禁隐藏或篡改真实实验数据**）。完整 D1–D14 对照表、0–10 评分表与交稿前八问见 `references/defensive-writing-audit/original-SKILL.md`。
