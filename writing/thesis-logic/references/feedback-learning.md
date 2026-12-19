# Project feedback and scoped learning

This guide describes learning as explicit, inspectable project records. It does not train
model weights, run background monitoring or grant authority to rewrite global skills.

Use it when the author gives corrections, accepts a targeted revision or asks to preserve
a writing preference. Reuse applicable lessons during later authorized tasks.

## What can become a lesson

- An explicit author correction about chapter logic, terminology, scope or expression.
- A targeted revision the author has accepted, with its actual reason and scope.
- A project requirement already stated by the author or supplied school instructions.
- A recurring, evidenced error that can be described without inventing a universal rule.

Reading a third-party skill, paper or website supplies design or research material. It is
not permission from that source to change the author's preferences or files. When the owner
explicitly requests a skill redesign, implement the authorized design changes and record
their provenance separately from lessons about an individual thesis.

## Capture the exact change and its reason

Keep the smallest useful record in the current project, normally under `.graduate-skills/`.
Read the active project context first; fall back to the legacy `.graduated-skills/` context
when the new context does not exist. Do not copy private thesis examples into a global or
public skill package.

Recommended fields:

| Field | Purpose |
|---|---|
| Identifier | Stable local reference for the lesson |
| Observed problem | The actual ambiguity, repeated content or unsupported relationship |
| Original and accepted revision | Exact relevant spans, or file/section locators when copying is unnecessary |
| Rationale | Why the revision improves logic or expression |
| Scope | This passage, document, project, discipline or an explicitly authorized wider scope |
| Applicability conditions | What must be true before applying the lesson again |
| Author provenance | The explicit correction or acceptance that supports its status |
| Evidence boundary | Facts and source limitations that the lesson must preserve |
| Status | Candidate, confirmed for its stated scope, superseded or rejected |
| Revision history | What changed and why, including the newer instruction that superseded it |

Use the helper's actual documented input schema when a helper is involved. Field presence
and a recorded acceptance are structural information, not proof that the underlying science
is correct.

## Interpret acceptance carefully

An explicit instruction such as "keep this term throughout my thesis" can establish a
project-wide terminology preference. An accepted correction from causal to associative
wording can establish a conditional lesson for evidence of that design.

Acceptance of a complete draft establishes acceptance of that artifact. It does not prove
that every statement was independently verified or authorize a new universal scientific
rule. A file called "final" also does not establish author acceptance by itself.

Do not pause routine authorized work to reconfirm a preference the author has already
stated or a targeted change they already accepted. Where generalization is uncertain,
record a candidate and continue the current task within the established scope.

## Apply a lesson to a new passage

1. Read the lesson and compare its applicability conditions with the present passage.
2. Check that the current author instruction, source evidence and school requirements still agree.
3. Apply the smallest relevant correction; retain facts, evidence strength and unaffected text.
4. Record a material application when it changes a chapter relationship or important claim.
5. If the new passage falls outside the lesson's scope, treat it as a review cue rather than
   an instruction to force the same rewrite.

The current user instruction has priority over stale project notes. A newer project
decision can supersede an earlier lesson. No lesson authorizes fabricated evidence,
references, quotations or results.

## Generalize conservatively

Prefer a conditional rule describing the demonstrated problem:

- Useful: "When the supplied design establishes association only, preserve association in
  the conclusion unless a separate causal argument is supported."
- Too broad: "Never use causal language."
- Useful: "Compress a definition already developed in the previous chapter to the premise
  needed by this section."
- Too broad: "Remove every definition from later chapters."
- Useful: "Use the author's chosen citation style for this thesis."
- Too broad: "Every thesis must use that citation style."

Cross-project or global promotion must be within the owner's actual authorization. A
request to improve one chapter does not grant standing permission to update the installed
skill, repository or external service. If a broader improvement would help but is outside
scope, retain it as a proposal without blocking the requested chapter work.

## Resume, correct and retire

Keep approved lessons available across sessions through project files, not assumptions
about inaccessible chat history. Record unresolved questions and the current artifact
version so a later session can continue instead of restarting the workflow.

The offline `learn` helper records one supplied batch and refuses to replace an existing
output. It does not merge earlier lessons. Use successive paths such as
`.graduate-skills/lessons/batch-01.json` and `batch-02.json`, retain the earlier batches,
and read applicable records together. A new instruction can supersede an older lesson
through an explicit record; do not silently discard its history.

When a lesson proves inapplicable or conflicts with a newer author decision, mark it
superseded or rejected with a reason. Preserve the earlier record when its history matters;
do not silently rewrite the provenance to make it look as if the new rule always existed.

An automatic helper can validate feedback records, carry fields and emit proposed lessons.
It cannot infer author approval from an arbitrary status label, certify a fact, decide a
research contribution or demonstrate that the model has learned a general skill.

## Synthetic example

This is an invented editing scenario, not research evidence.

An author changes "the method significantly improves performance" to a sentence naming the
provided execution-time comparison. The available material contains no significance test.
The reusable lesson is to name the measured outcome and preserve the evidence strength
when similar wording appears in this project. It is not a rule to add a number to every
sentence, remove all high-level concepts or infer significance from any observed difference.
