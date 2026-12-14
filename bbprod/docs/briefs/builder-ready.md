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
