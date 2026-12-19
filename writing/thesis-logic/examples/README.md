# Synthetic offline audit example

Every source and statement in these small fixtures is synthetic. They are for exercising the audit
commands, not for use as research evidence or as a bibliography in a paper. No manuscript or reference
library from a real author is included.

Run from the repository directory (one line per command works in PowerShell and common shells):

```sh
python scripts/graduate_audit.py inventory --paths examples/prior-chapter.txt examples/prior-references.json --out .graduate-skills/demo-inventory.json
python scripts/graduate_audit.py check --prior .graduate-skills/demo-inventory.json --references examples/candidate-references.json --draft examples/draft.txt --out .graduate-skills/demo-check.json --target 2 --tolerance 0
```

`review_required` is expected: the fixtures deliberately include a reused title, incomplete eligibility,
metadata-only reading and a repeated passage. Read the JSON flags and the evidence guide; the helper
does not repair the draft, fetch missing papers or establish whether any journal claim is true.

For a real writing task, replace these fixtures with authorized prior chapters, actual adopted references
and inspected source material. Keep the generated `.graduate-skills` directory in your own project and
out of public repositories.
