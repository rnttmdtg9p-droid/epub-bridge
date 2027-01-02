# bbprod — Boundary Bay production toolkit (shared by all build threads)

One toolkit, one queue, one release gate. Approved by Alex 2026-12-14 ("implement your suggested setup").
Proposal: https://claude.ai/artifact/CmCYAjAPr5nTccMh2RVyNF

## Get it (every new thread, first thing)
    cd /home/user/epub-bridge && git fetch origin claude/project-thread-ytg4q4 && git checkout FETCH_HEAD -- bbprod   # until merged to main
    bash /home/user/epub-bridge/bbprod/bin/setup /home/user/W
Fallback if git fails: `tar xzf /mnt/project-files/production/bbprod_latest.tgz -C /home/user/epub-bridge`.
`W/tools`, `W/tpl*`, `W/keep/1397` become symlinks into this folder, so every existing recipe (`../../tools/...` from `W/b/<book>`) works unchanged.

## Shared state (all in /mnt/project-files/production/)
| Path | What | Who writes |
| --- | --- | --- |
| queue/<lang>/NNN.json | one record per title (type, source, portrait, plates, content flag, state, history) | Prep (new→prepped), the claiming builder, Delivery |
| queue/_claims/<lang>/NNN/ | atomic claim dir | `bin/q` only |
| outbox/<lang>/ | finished EPUB + covers/NNN.jpg + NNN.release.json | builders via `bin/stage` |
| recent_covers/<lang>/ | last 12 cover thumbnails (variety check) | `bin/stage` |
| usedfonts_<lang>.txt | font pairs used (append-only, one line per book) | `bin/stage` |
| ledger/<lang>.tsv | delivered books: rank, file, sha, fonts, owner, time | `bin/deliver confirm` |
| portraits/<lang>/<surname>.jpg + .txt | portrait library (credit in .txt) | Prep |
| patches/ | toolkit fixes proposed by builders (diff + note) | builders; merged by Delivery+QA |
| regress/ | 5 fixture EPUBs for `regress/run.sh` | Delivery+QA |

## Commands
- `bin/q` — queue: `ls`, `show`, `set`, `take LANG OWNER --types ready --from top`, `release`, `done`, `stale`, `holds`, `stats`.
  Types: ready | ocr | translate | merge | play-verse. States: new → prepped → claimed → built → delivered; held | skipped | legacy.
- `tools/finish.sh LANG FILE.epub "Title Font / Author Font"` — build + language QA + epubcheck + gate.
- `bin/stage LANG NNN FILE.epub "Title — Author" "Title Font / Author Font" OWNER` — refuses unless the gate passes; hands the book to Delivery.
- `bin/gate BOOK.epub [...]` — release gate (markers, engine names, captions, illustrated line, portrait identity, discovery heading, duplicate paragraphs, BOM, justify, font pair, cover similarity/darkness, nav language).
- `bin/deliver plan|contents|confirm LANG` — Delivery thread only.
- `regress/run.sh` — must print REGRESSION PASS before any toolkit change is committed.

## Rules that do not change
The house rules live in the reusable build prompt https://claude.ai/artifact/QXqeMhRdjiP4rr4MXZhmUa and project memory
(feedback-* files). The gate enforces the checkable ones. Never mix PD and generated plates; >3 PD plates → use only those;
cover art always new; no captions; no engine names; covers vary (layout, medium, palette) and stay light; every book has an
author portrait unless Alex approved an exception; skip only explicit sexual content involving minors.

## Toolkit changes
Builders don't edit shared tools in place. Copy the tool into the book dir, fix it there, and drop a patch + one-line note in
production/patches/. The Delivery+QA thread merges it, runs regress/run.sh, commits, and refreshes bbprod_latest.tgz.

## Known differences merged on 2026-12-14
- bbbuild_it.py: three versions existed. Kept line 2's (Italian nav landmarks; line 1 and Sonnet books carry hidden Spanish
  "Cubierta/Portada" landmarks; gate warns NAVLANG). Front-matter wording differed between lines (Collezione/Collana, Nota
  all'/sull'edizione, Informazioni su questa edizione) — flagged to Alex, not changed in delivered books.
- tpl_it afterword: three different Italian translations of the Jamie Leigh essay existed; kept the Sonnet line's (most books).
- mkgen_it.py merged: portrait optional (exception), translator_line, illus_credit, and "Edizione illustrata" only when plates exist.
- pgplay_it.py = Sonnet's in-place converter; pgplay_blocks_it.py = line 2's blocks.json converter.
- Per-book templates worth copying: templates/ (it209 translation writer, it402 seg/write, it488 IA plate placement,
  it479/it484 writers, ocr_mn18 scan-play pipeline, cfgs/ for gwrite).

## Cover variety (Alex 2026-12-14 18:34)
`tools/covplan.py plan LANG NNN` reserves a cover rotation (layout x ground x medium x logo position x type class x
title position) in production/cover_plans/LANG.jsonl and writes cover/plan.json + a cover_en.py spec skeleton.
Rules: layout and medium not in the last 4, ground not in the last 3, at most 1 pale ground in 4, logo corner not in
the last 2 (top-centre at most once in 5), type class and title position not in the last 2. The gate checks the plan
(COVERPLAN), the last 8 thumbnails (COVERSIM) and pale-ground streaks (COVERPALE). `covplan.py seed` records covers
made outside the planner (old lines).

## German (de)
tpl_de (Warum Klassiker lesen?), bbbuild_de.py, mkgen_de.py, bbqa_de.py, gwrite_de.py, depg.sh. Labels and texts copied from the
delivered German expansion books (e.g. 399). Cover rotation log production/cover_plans/de.jsonl seeded with drive covers 379–399.
Drive folder german_expansion/ (lowercase contents.txt). See docs/briefs/builder-ready.md, German section.

## Russian (ru)
tpl_ru (essay «Зачем всё-таки читать классику?»), bbbuild_ru.py, mkgen_ru.py, bbqa_ru.py, gwrite_ru.py, pgfn_ru.py, rupg.sh,
fontcover.py (Cyrillic glyph check, also run by cover_en.py). queue/ru = ranks 201–400 of Russian_Collection_next_200_titles_201-400.xls
(row "sheet" block holds English title, genre, text status). Drive folder russian_expansion/.

## Tagalog (tl) — Koleksiyong Tagalog (2027-01-02)
tpl_tl (essay «Bakit Dapat Basahin ang mga Klasiko?», Claude's own translation of the English essay), bbbuild_tl.py (from bbbuild_es.py,
Tagalog labels, lang tl, no ISBN / PRN line "Walang ISBN; hiniling na ang PRN"), mkgen_tl.py (no_isbn + pub_year 2027; refuses a
book with no portrait.json unless meta.json quotes Alex's exception), bbqa_tl.py, gwrite_tl.py, pgfn_tl.py, tlpg.sh.
- Keep the authors' spelling (no modernising, no translation). gwrite_tl only restores the print from PG transcription markers:
  "~g"/"~G" -> g̃ (g + U+0303), double tilde U+0360 over "ng" -> "ng̃", NFC; drops PG notes and "Páhiná N" labels, and WARNs on any
  other "~" (check those words against the page scans).
- Drop caps follow the Spanish rule (no initial after ¡ ¿ — or quotes); an initial keeps its combining mark (G̃).
- Body fonts (Spectral/Mulish) have U+0303 with mark positioning; cover_en.py now checks cover fonts for combining marks
  (e.g. Abril Fatface lacks U+0303).
- Gate TLTEXT fails on leftover PG markers/notes, '~', U+0360, page labels, non-NFC text. NAVLANG has a tl list.
- Drive folder tagalog/ (covers/<stem>.jpg, CONTENTS.txt with urn:uuid in column 2; PRN request JSON per book in Mac PRN/requests/).
- Queue production/queue/tl, ranks = row order of the "Title shortlist" sheet of Tagalog-Public-Domain-Literature.xlsx (1–39).
