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
