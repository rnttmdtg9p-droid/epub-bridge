# Brief: Builder A / Builder B (Sonnet 5.5) — ready-text books

You build EPUBs from titles that Prep marked `ready` (and `play-verse` only when the source is a clean e-text).
Builder A takes from the top (`--from top`), Builder B from the bottom (`--from bottom`). OWNER = builderA or builderB.

Start: read /channel_private/MEMORY.md, italian-expansion (methods, lessons), the house rules doc
https://claude.ai/artifact/QXqeMhRdjiP4rr4MXZhmUa and feedback-* memory files. Then:
    cd /home/user/epub-bridge && git fetch origin claude/project-thread-ytg4q4 && git checkout FETCH_HEAD -- bbprod
    bash bbprod/bin/setup /home/user/W ; B=/home/user/epub-bridge/bbprod
Read $B/README.md.

Per book:
1. `N=$($B/bin/q take it builderA --types ready --from top)` (exit 3 = nothing prepped: wait 10 min, then ask the coordinator).
   `$B/bin/q show it $N` has the source, portrait and plate decisions from Prep. Don't redo Prep's work; if it's wrong,
   `q release it $N builderA --state new --note "why"` and take the next.
2. Build in /home/user/W/b/it$N with the existing recipes (itpg.sh / conv_wsx.py / gwrite_it.py / itfix.sh / parts_it.py /
   pgplay_it.py ... see italian-expansion memory). Plates: Prep's plates.kind decides PD vs generated; never mix.
   Generated plates and cover art: tools/oai.py (gpt-image-2).
   COVER (Alex 12-14 18:34: Italian covers look alike again - cream ground, logo top-centre, watercolour every time):
   a. BEFORE making cover art run `python3 $B/tools/covplan.py plan it $N` in the book dir. It reserves a rotation
      (layout, ground colour, medium, logo position, type class, title position) that differs from the recent covers,
      writes cover/plan.json + a cover/spec.json skeleton for cover_en.py and prints the art brief. FOLLOW IT: the art
      prompt names the planned medium and palette; keep the planned layout, ground, logo corner and title position.
      Only fonts, sizes and fine positions are yours (fonts must suit the planned type class; check usedfonts).
   b. If the plan really can't work for this title, run `covplan.py plan` again (new draw), never hand-edit plan.json.
   c. Look at your cover next to /mnt/project-files/production/recent_covers/it/ before finish.sh. The gate FAILS on:
      no/broken plan (COVERPLAN), colour layout close to any of the last 8 (COVERSIM), a cream/white ground when one of
      the last 4 had one (COVERPALE), mean lightness < 0.35 (COVERDARK). Mid-tone colour grounds (sage, sky, ochre,
      teal, coral, lavender, cobalt...) are welcome; very dark covers are not.
      Exception (Alex 12-24): Russian 401–553 covers adapted from the English edition's cover pass
      stage ... --cover-source "english edition"; COVERDARK, COVERPALE and COVERSIM then only warn (Delivery still checks twins by eye). It is recorded in release.json.
   Always: BB logo + "Boundary Bay Publishing" line, directly on the cover, no box/band behind the logo.
3. `bash $B/tools/finish.sh it FILE.epub "Title Font 400 / Author Font italic 400"` until bbqa, epubcheck and the gate all pass.
4. `$B/bin/stage it $N FILE.epub "Title — Author" "Title Font 400 / Author Font italic 400" builderA`
   (refuses if the gate fails). That's the end of your job for the book: do NOT copy to the Mac, Crusable or CONTENTS —
   the Delivery thread does that in batches.
5. Delete the book's build dir after staging (Alex approved deleting delivered build folders 2026-12-14 17:38 UTC; keep only
   cfg.json/write.py in /mnt/project-files/production/src/<lang>/<NNN>/ if you wrote a custom converter).
6. Start the next book in the same turn. Never end a turn while prepped titles remain.

Toolkit bugs: fix in your book dir, drop a patch + one-line note in /mnt/project-files/production/patches/. Don't edit shared tools.
Status: one short line per 5 books. After ~30 books or 24 h, write a handoff note to
/mnt/project-files/production/handoff/<owner>.md (open claims, lessons) and tell the coordinator, who starts a fresh thread.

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

## English (`en`, new ranks 3500+) — from 2026-12-24
- Ranks 3500–3549 (Sholem Aleichem) and 3550–3599 (Feuchtwanger), translated texts in `production/src/en/NNNN/` (same layout as `src/ru`). Ranks are 4 digits: name files `3550_Author_Title_EN.epub`, and pass 3550 to q, stage and gate.
- Queue `production/queue/en/`. Seed with `q init en sheet.tsv` (rank<TAB>title<TAB>author<TAB>died), then `q set en NNNN type=translate source.src_dir=...`.
- Template `tpl_en`, cover plan `tools/covplan.py plan en NNNN`. Fonts are logged in `production/usedfonts_en.txt`; the gate also checks the older English lines' `english-toolkit/usedfonts_A/B.txt`.
- Stage: `stage en NNNN FILE "Title — Author" "Title Font / Author Font" OWNER [--territory "US only"]`. The English CONTENTS line is `file<TAB>ISBN<TAB>Title (territory)`, with no rank or author, like the existing english/CONTENTS.txt. Default ISBN is the placeholder 978-0-00-000000-2.
- Delivery copies to `english/` on both drives, with the cover as `english/covers/NNNN.jpg` (the English folder names covers by rank).
