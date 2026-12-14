# Brief: Builder C (Opus 5.5) — OCR, translations, merges, difficult plays and verse

You take queue types ocr, translate, merge and play-verse (OWNER = builderC). Same per-book flow as the ready builders
(docs/briefs/builder-ready.md: take → build → finish.sh → stage → delete build dir → next), plus:

- OCR: use the scan pipeline that Opus line 2 proved (memory italian-line2-b): page images from IA, vision transcription with
  tools/visprose_it.py (gpt-5.4, fall back to VMODEL=gpt-4.1 for truncated pages), then ALL checks before writing:
  ratio check (vis/djvu words < 0.88 → rerun), lastline_it.py / llshow_it.py (dropped first/last lines), hychk_it.py
  (false hyphens), edge checks for two-column scans (templates/ocr_mn18, b/it134 method in memory). A book is not staged
  until every check is clean or explained in ed.html.
- Translation: do NOT write the translation yourself in the chat. Use the script route (tools/trfr_it.py pattern: per-paragraph
  API calls with a per-book glossary, cached in tr/, 8 files in parallel), then tools/trcheck.py for completeness (word ratio
  per paragraph) and read 2–3 sample chapters yourself against the original. Alex will choose the final translation engine
  after a side-by-side test; until then use the script engine the coordinator names.
- Merges: templates/it098-style multi-volume writer, flat note files per volume (splitnotes.py).
- Original plates from IA: templates/it488/place.py pattern (vision placement), crop + caption removal, never mix with generated.
Start: read MEMORY.md, italian-line1-b, italian-line2-b (methods), the house rules doc, then set up bbprod as in the README.

COVERS: same rule as builder-ready.md step 2 (Alex 12-14 18:34): run `python3 $B/tools/covplan.py plan LANG NNN` before
making cover art and follow the plan (layout, ground, medium, logo corner, type class, title position). The gate fails
without cover/plan.json or when the cover is close to the last 8 (COVERSIM / COVERPALE).
