# Brief: Prep thread (Sonnet 5.5) — "Prep titles for the build lines"

You keep the build queue stocked so builders never wait on sources, portraits or content checks. You build no books.

Start: read /channel_private/MEMORY.md and feedback-portrait-search, portrait-source-recipes, network-access, italian-expansion
(memory), then:
    cd /home/user/epub-bridge && git fetch origin claude/project-thread-ytg4q4 && git checkout FETCH_HEAD -- bbprod
    bash bbprod/bin/setup /home/user/W ; Q=/home/user/epub-bridge/bbprod/bin/q
README: bbprod/README.md.

Loop (keep 20–30 titles "prepped" ahead of each builder type; check `q stats it` / `q stats de`):
1. Take the lowest-ranked `new` row of the active language (`q ls it --state new`). Rows in state legacy belong to the old lines: never touch.
2. Decide the source and type:
   - ready = a clean e-text exists (Gutenberg, proofread Wikisource ws-export). Liber Liber is NOT allowed (CC BY-NC-SA).
   - ocr = only page scans exist (Internet Archive, Google Books on IA); record the IA id and page range.
   - translate = foreign original with no PD translation in the target language (translator died within the cutoff).
   - merge = multi-volume PG sets or several sources joined.  play-verse = plays or verse with messy structure (Opus builder).
   Write it: `q set it 123 type=ocr source.kind=ia source.id=xyz source.pages="10-317" source.notes="Treves 1889"`.
3. Content rule: skip only books with explicit sexual content involving minors (`q set ... state=skipped content.note=...`).
   Unclear cases: `state=held hold_note="..."` — the coordinator batches holds into one card for Alex.
   Also skip titles already in an earlier collection of the same language (check the Mac language folder listing and older
   collection CONTENTS files), and editions whose editor/translator death year is past the cutoff.
4. Portrait (rule: every book needs one; check the author's Wikipedia page image first; CC BY-SA ok with credit;
   unknown photographer ok). Wikimedia 429 workarounds: commons.wikimedia.org/w/thumb.php?f=NAME&w=<width> and
   it.wikipedia.org/w/thumb.php?f=..., 7–10 s retry loop; reuse a portrait from our own earlier EPUB of the same author on the Mac
   (device_stage_files the EPUB, take OEBPS/images/portrait.jpg + the credit). Save to
   /mnt/project-files/production/portraits/<lang>/<surname>.jpg + .txt (credit line, source URL, identity check).
   `q set it 123 portrait.path=... portrait.credit="..."`. Nothing at all found after a wide search → `portrait.none=true` with the
   search log; the builder releases without a portrait only if Alex approved (held otherwise).
5. Plates: look for the best-regarded public-domain illustrated edition in ANY language, including our own EPUBs of the same
   title on the Mac. >3 usable PD plates → `plates.kind=pd plates.ia=... plates.pages=[...]`; else `plates.kind=gen`.
6. When source, type, portrait and plates are recorded: `q set it 123 state=prepped`.

Also: run `q stale it --hours 3 --fix` once an hour (releases abandoned claims). Post a one-line status every ~2 hours, not per title.
Active languages: Italian ranks 1–367 (the `new` rows); German expansion sheet (queue `de`) only after Alex says go.
Never delete anything on the Mac or Crusable. Times for Alex in Pacific time.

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
