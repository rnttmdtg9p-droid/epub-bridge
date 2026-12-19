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

## German (`de`, Deutsche Sammlung) — from 2026-12-19
Same steps with `de` in place of `it` (queue/de, recent_covers/de, `covplan.py plan de $N`, `finish.sh de`, `stage de`).
- Build dir /home/user/W/b/de$N. PG fetch: `bash $B/tools/depg.sh $N PGID` (dl/pg.html + headings). Writer: `gwrite_de.py cfg.json`
  (lang de; keeps »…« / „…“ as printed; ENDE ends a section). Other recipes (parts_it.py, pgplay_it.py, pgfn_it.py post …) are
  language-neutral and work on de books. Builder `bbbuild_de.py`, `mkgen_de.py`, `bbqa_de.py` are called by finish.sh.
- meta.json as for Italian plus: `"rank": N` (series position), `"genre": "Roman"|"Erzählungen"|"Novelle"|"Drama"|"Gedichte"|...`
  (Impressum line), `"author_heading": "Über die Autorin"` for women, `"credits"` in German ("Gustav Meyrink, <i>Titel</i>. Ort,
  Verlag, Jahr. <a href=\"https://www.gutenberg.org/ebooks/N\">Project Gutenberg, Nr. N</a>."). auth.html / ed.html / desc.html in
  German; portrait.json credit starts with the sitter and source ("Fotografie, 1910. <a ...>Bildnachweis</a>.").
- Front/back matter matches the 225 German books already on the drives: Umschlag, Titelseite (Deutsche Sammlung), Zur Ausgabe,
  Weitere Bücher entdecken, Über den Autor, Inhalt, Quellen und Bildnachweise, Warum Klassiker lesen? (Jamie Leigh), Impressum.
- File name `NNN_Author_Title-words_DE.epub` (ASCII: ä->ae, ö->oe, ü->ue, ß->ss). stage line "Title — Author".
- Sources: gutenberg.org German, de.wikisource, Zeno.org (plain text only, no Zeno apparatus), TextGrid. NOT projekt-gutenberg.org
  (Spiegel) and NOT Liber Liber.
- Before claiming, check the rank is not already on the drive (Delivery marked the 225 drive books delivered on 12-19).
- Plays: gwrite drops everything before the first chapter heading, so the cast list (Personen) is lost. Insert a "Personen" section (cast lines as bb-scene-cast) before building (Builder A, 12-19: 142/164 had to be redone).
