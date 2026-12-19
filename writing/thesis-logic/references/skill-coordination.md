# Coordinate optional research skills

Graduate Skills owns the thesis task contract: author intent, degree and institutional requirements,
section role, chapter handoff, concrete expression, source policy and final integration. Select a specialist
for a named subtask. A paragraph edit does not activate a full research-to-paper pipeline. The core works
without third-party suites.

## Read the actual installation

Find an adapter in the host's available-skill catalogue and read its actual entrypoint and relevant mode.
Record its identity/version when it affects the result. A README can describe another release; an installed
folder does not establish that its APIs, packages, credentials or source access work. Name only adapters used.

| Work | Suitable optional adapter | Handoff and bounded result |
|---|---|---|
| Research question or whole-paper plan | `academic-research-suite`, e.g. `ars-plan` | Give degree, question, constraints and materials; return the plan and unresolved decisions. |
| Explicit systematic screening | ARS `sr-screener` or an applicable `literature-review` mode | Establish eligibility and study/report identities; a literature-review label alone is not an explicit screening task. |
| Literature discovery | `nature-academic-search` or `literature-review` | Give search scope, source policy and prior references; return queries, selected records, content read and access gaps. |
| Argument reconstruction | `nature-writing` or `scientific-writing` | Give the section's job, incoming premise, outgoing result and evidence; return the argument with claim/source links. |
| Local academic editing | `nature-polishing` | Preserve language and facts; replace generic expression with supported detail within the requested scope. |
| Bibliographic fields | `nature-ref-verifier`, `citation-management` or ARS `ars-citation-check` | Return field matches and unresolved identities; DOI existence is separate from semantic support. |
| Close reading | `nature-reader`, `nature-paper-card` or `nature-paper-xray` | Distinguish actual report content, interpretation and unanswered questions in the supplied reading scope. |
| Statistics and analysis | `statistical-analysis`, `experimental-design` or a suitable library skill | Establish sampling unit, estimand, design and dependencies; return reproducible computation and uncertainty. |
| Figures | `scientific-visualization` or `nature-figure` | Supply data and caption purpose; disclose execution and visual inspection of the artifact. |
| Word/PPT | `nature-paper2word`, `nature-paper2ppt` or a host document skill | Preserve the school's template and verify the artifact with available rendering tools. |
| Review or rebuttal | `nature-reviewer`, `peer-review`, ARS reviewer/revision or `nature-response` | Keep critique, revision and response tasks distinct; retain author-owned scientific decisions. |

This is a routing aid, not an exhaustive capability ranking. Select one appropriate specialist per job
instead of running redundant full pipelines by default.

## Handoff contract

Carry the minimum useful context between specialists:

1. Current author request, language, degree/institution rules and permitted outputs.
2. Section ID, question, incoming premises, local contribution and next-section handoff.
3. Source IDs, evidence locations, actual reading scope and unresolved support/access issues.
4. Concrete details already used elsewhere and necessary repeated-conclusion dispositions.
5. Files that may be read/edited and existing authorization for external transmission.

The integrating assistant reconciles terminology drift, unsupported additions and duplicated claims.
Parallel work can separate independent source reads or reviews; repeated headings do not establish reviewer
independence. Record the actual separation when relevant. Do not invent consensus or a numerical quality score.

## Dependencies and fallback

`python scripts/graduate_audit.py doctor` checks the core and optional entrypoint paths. It does not test
service logins, analysis packages or literature access. `--require-nature` explicitly checks the historical
three Nature adapters; normal operation accepts standalone use.

Use functioning host connectors or lawful public sources when a named tool is unavailable. Record the
failed capability and the alternative actually used. Finish independent work while a blocked claim or
computation remains unresolved; do not substitute a different paper version or invent a calculation result.
Preserve the host's active model, collaboration settings and author choices. Third-party model names,
slash commands, shell dialects, output-language defaults and journal preferences do not override them.
Use optional hooks, paid/cloud services only when needed and authorized. Follow source licences rather
than copying or redistributing third-party prompts as this project's code.
