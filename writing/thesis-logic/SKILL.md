---
name: thesis-logic
description: 审查并完善本硕博论文的逻辑完整性、章节衔接、跨章实质复用与证据-主张对齐。适用：导师批「逻辑太简单/论证跳跃/段落接不上/结论强于证据」。不适用：单纯去 AI 句式痕迹（转 academic-deai-polish）或文献真伪核对（转 citation-fabrication-guard）。
license: MIT
version: 2.0.1
module: KI
modules: KI
sources:
- GitHub `YongxuJin/graduate-skills`（MIT，3★，commit 1ae5dcf，2026-12-19 实拉，上游 v2.0.0；本地改名 thesis-logic；SKILL.md/LICENSE/README/agents/references/examples/scripts 装入，docs/.github/CHANGELOG 未复制）
metadata:
  version: 2.0.1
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


## 二·A · 可执行闸门：先钉 skills_root，再读 doctor 回显

- 来源（2026-12-31 本库实读）：`scripts/graduate_audit.py` 默认 `--skills-root` 取 `Path(__file__).resolve().parents[2]`；上游是 skills/<名>/scripts，入库后成 <模块>/<名>/scripts，同一表达式落到模块目录（本库实测回显 `skills_root: …/writing`，三适配器列全 false 却 `ready:true`、退出码 0），根错不改绿灯，属静默失效。
- 判据 1 钉根不靠层级：跑 `scripts/skills_root_gate.py` 的 --resolve 起始目录，向上找 `_tools/learning_loop.py` 或 `.git`，不写死 parents[N]。
- 判据 2 显式传根：`scripts/graduate_audit.py` doctor 必须带 --skills-root "<钉住的根>"，不依赖默认值。
- 判据 3 回显必核：`scripts/skills_root_gate.py` --inspect doctor.json --root "<钉住的根>"；ROOT_ECHO_MISMATCH / ROOT_NOT_ABS / MARKER_ABSENT 任一即 STOP。
- 判据 4 ready 只算 standalone：`ready:true` 仅表示本包可独立跑，不代表三适配器可用；适配器结论只认 --require-nature 且根已钉住。
- 判据 5 三命令必填参数：outline 要 --map 与 --out，precision 要 --draft 与 --out，learn 要 --feedback 与 --out；漏参是 exit 2 的 typed JSON，不得当业务结论。
- 退出条件：闸门 rc=0 且回显根与钉住根逐字相等，才写审查结论。复核：`scripts/skills_root_gate.py` --self-test（12/12）。提升层：工具（根探测+回显核对）/ 工作流（先钉根再读结论）。

## 本地入库注（2026-12-19）

- 上游：GitHub `YongxuJin/graduate-skills`（MIT，3★，上游版本 2.0.0，commit `1ae5dcf`，2026-12-14）。本地目录与 name 改为 `thesis-logic`，正文未改，仅补 frontmatter 字段与本注。
- 定位：**论文语言逻辑 / 章节衔接 / 精确表达**，对症「语言逻辑太简单、论证跳跃、段与段接不上」。
- 用法：`python scripts/thesis_review.py outline|precision|learn ...` 与 `python scripts/graduate_audit.py doctor|inventory|check ...`（离线辅助，只出候选提示，不证明语义连贯/来源真实；机器检查与人工阅读分开写结论）。
- 姊妹技能：去 AI 味量化审计 → `writing/academic-deai-polish`；中英双轨扫描与三轮协议 → `writing/academic-deai-polish`。
