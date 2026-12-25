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

## Russian (`ru`, Русская коллекция, ranks 201–400) — from 2026-12-23
Same steps with `ru` (queue/ru, recent_covers/ru, `covplan.py plan ru $N`, `finish.sh ru`, `stage ru`). Drive folder russian_expansion/
(NOT the old russian/ folder). Provisional ISBN 978-0-00-000000-2 (Alex gave no Russian ISBNs).
- Build dir /home/user/W/b/ru$N. `rupg.sh $N PGID` for PG, else ru.wikisource / IA scans. Writer `gwrite_ru.py cfg.json` (lang ru, «» as
  printed, КОНЕЦ ends a section). Builder `bbbuild_ru.py`, `mkgen_ru.py`, `bbqa_ru.py`; endnotes `pgfn_ru.py post src notes.json`
  (lang ru, "Примечания"). Front/back matter wording = the Russian books on the iMac (Об этом издании, Откройте другие книги,
  Об авторе, Содержание, Иллюстрации и источники, «Зачем всё-таки читать классику?», Выходные данные).
- meta.json extras: rank, genre, translation_credit (foreign books: old translator + edition, or "Перевод с … выполнен для этого
  издания."). Translator on the title page: meta translator (prefix "Перевод: ") or translator_line. Old translations: the
  translator must have died 1955 or earlier; otherwise own translation (Builder C, by script).
- File name `NNN_Author_Title-words_RU.epub` in Latin transliteration (Grin_Alye-parusa). stage line «Title — Author» in Russian.
- Dialogue starts with a dash: no drop cap there (builder already does this, as for Spanish).
- COVERS: same covplan rotation and gates as the other expansions (not the old 15-genre Russian templates). Fonts MUST have
  Cyrillic: cover_en.py now refuses fonts that lack the title/author glyphs (check with `python3 $B/tools/fontcover.py "Family" "текст"`).
  Cyrillic-capable families include Cormorant Garamond/SC/Unicase, EB Garamond, Playfair Display (SC), Lora, PT Serif, Literata,
  Alegreya, Prata, Old Standard TT, Yeseva One, Ruslan Display, Oranienbaum, Forum, Ledger, Kurale, Vollkorn, Merriweather, Roboto Slab,
  Kelly Slab, Podkova, Oswald, Montserrat, Raleway, Rubik, Unbounded, Russo One, Jost, Manrope, Tenor Sans, Poiret One, Philosopher,
  Comfortaa, Lobster, Marck Script, Bad Script, Caveat, Great Vibes, Amatic SC, Stalinist One, Seymour One.
- 399 and 400 are held until 2027-01-01 (authors died 1956).
