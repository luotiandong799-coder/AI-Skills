# Project records and offline review tools

Keep thesis records at `.graduate-skills/` in the author's project. Existing `.graduated-skills/` records
remain readable when the new location is absent. Preserve historical files and source manuscripts.
A filename such as "final" does not establish author approval.

| Record | Purpose |
|---|---|
| `context.json` | Language, degree, discipline, institution rules, source policy, chapter paths and working/approved states. |
| `chapter-map.json` | Questions, purposes, declared input/output tokens, dependencies and handoff targets. |
| `prior-inventory.json` | Earlier passages and adopted references actually read for reuse review. |
| `specific-claims.json` | Concrete claims, evidence locations, chapter roles and reuse dispositions. |
| `feedback.json` / `lessons.json` | Author feedback, scoped candidate/accepted lessons and provenance. |

Use only records needed by the task. Missing whole-thesis context limits a continuity conclusion without
blocking a useful local edit. Keep project records out of global skills, public repositories and release ZIPs.
Unselected search results are not previously cited literature.

## Inventory and citations

```sh
python scripts/graduate_audit.py doctor
python scripts/graduate_audit.py inventory --paths "prior-chapter.docx" "used-references.json" --out ".graduate-skills/prior-inventory.json"
python scripts/graduate_audit.py check --prior ".graduate-skills/prior-inventory.json" --references "selected-references.json" --draft "current-draft.txt" --out ".graduate-skills/check.json"
```

Exclude current drafts/candidate pools from directory input with `--exclude`. Both state-directory names
and the report being written are excluded from recursive discovery. Explicitly supplied state files remain
readable. Plain text, Markdown, JSON/BibTeX/RIS, LaTeX and main Word paragraphs are supported; PDF/scans
need separate reading/OCR. Read scope remains visible in the report.

There is no universal reference count or journal ranking. Add `--target 20 --tolerance 2` only for an actual
requested count. Default policy is `author-defined`; `--source-policy cas1-or-ni` or `cas1-and-ni` selects an
explicit scientific-journal profile.

Record each reference's identity, source type and actual access. For example:

```json
{
  "number": 1,
  "title": "Synthetic primary-source interpretation",
  "authors": [{"family": "Example"}],
  "year": 2024,
  "language": "en",
  "source_type": "book",
  "publisher": "Example Press",
  "identifier": "synthetic-local-catalogue-id",
  "reading_level": "relevant_sections",
  "reading_source": "author-provided text, chapter 2",
  "eligibility": {
    "route": "author_defined",
    "criteria": "Primary text required by the author's question",
    "basis": "Author's explicit corpus selection"
  }
}
```

Articles use journal, formal year, volume and pages/article number, or an actual online-first date.
Books use publisher and a suitable identifier; conference work uses its venue. DOI/title identity and
claim support are separate. Full text, sections, abstract and metadata-only reads are not interchangeable.
CAS edition/major category and official Nature Index records remain distinct.

## Thesis-specific helpers

```sh
python scripts/thesis_review.py outline --map examples/chapter-map.json --out ".graduate-skills/chapter-report.json"
python scripts/thesis_review.py precision --draft examples/precision-draft.txt --out ".graduate-skills/precision-report.json"
python scripts/thesis_review.py learn --feedback examples/feedback.json --out ".graduate-skills/lessons/batch-01.json"
```

`outline` checks declared nodes, dependencies, cycles and input/output handoffs, without inferring argument
truth. `precision` returns located wording candidates and rewriting questions; it does not ban phrases or
invent replacements. `learn` stores project-scoped candidates or a declared author acceptance; the program
cannot authenticate that declaration or change model weights. Read [thesis logic](thesis-logic.md),
[precise expression](precise-expression.md) and [feedback learning](feedback-learning.md) for semantic work.
The learning command records one batch and refuses an existing output path; it does not merge history.
Keep successive batches under new names and read still-applicable earlier lessons before later edits.

## Interpret reports within scope

All tools preserve `external_verification_performed=false` and `semantic_review_required=true`.
Field completeness, zero literal-overlap flags, a valid graph and accepted-feedback markers are records for
review, not certificates of originality, correctness, source quality or thesis acceptance. Check actual
text/source relationships and institution rules. Tools read inputs and write separate JSON outputs.

The legacy `scripts/graduated_audit.py` forwards to the canonical helper; version1 inventory kinds remain
accepted. With `--upgrade`, the installer preserves an old installation intact outside the skill directory
and creates a compatibility alias. Normal canonical upgrades preserve unknown files in place.
