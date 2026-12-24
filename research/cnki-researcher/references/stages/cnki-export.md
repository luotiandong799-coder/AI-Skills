<!-- Merged from research/cnki-export/SKILL.md (2026-12-24); shared Browser/Access/Evidence rules live in SKILL.md -->

# CNKI export

1. Resolve the requested set (single, selected list or all listed papers). Preserve exact titles and identities. Verify selected checkboxes before opening the visible 导出/参考文献 control; do not assume selection survives paging.
2. Prefer an offered native BibTeX option. Otherwise export the actual offered EndNote tagged or RIS format, or build verified structured JSON from detail metadata. Do not call a constructed conversion a native CNKI export.
3. For format details and schema read [references/formats.md](references/formats.md). Convert with [scripts/convert.py](scripts/convert.py):
   `python3 <skill-dir>/scripts/convert.py input.json --format json --output citations.bib`
   Formats: json, ris, endnote. Input encoding defaults to UTF-8; explicitly use --encoding gb18030 if confirmed.
4. The converter is offline and refuses incomplete author lists, conflicting duplicate metadata and unsupported record types. Resolve those from the source; do not weaken validation to force an export.
5. Validate the resulting file with an independent BibTeX parser when available, count unique entries, compare titles/DOIs/authors to the source and test Chinese names/special characters. The converter's successful exit alone is not an import test.
6. Deliver the .bib file and conversion provenance/warnings. Missing year/volume/pages remain omitted. If only a formatted GB/T reference is available, verify individual fields against the detail page before forming JSON; do not regex-guess all metadata from prose.
7. Optional Zotero: import the .bib through an available, documented local connector only when requested. No cookie transfer or bundled third-party push script.
