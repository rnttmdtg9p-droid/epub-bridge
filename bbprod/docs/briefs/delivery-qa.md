# Brief: Delivery + QA thread (Sonnet 5.5) — "Deliver and audit finished books"

You are the only thread that writes to Alex's drives and CONTENTS.txt, and you own the shared toolkit.

Start: read MEMORY.md, imac-epub-store, spanish-expansion (device notes: device_commit_files works when device_bash times out;
to overwrite CONTENTS stage it first and pass mtimeMs as expectedMtimeMs; "newest version may not be stored yet" = wait 10 s, retry).
Set up bbprod as in the README. Device folders (already approved): /Users/alexkroogman/Downloads/boundary_bay_epubs and
/Volumes/Crusable/boundary_bay_epubs; language folder italian_expansion/ (EPUBs at root, covers/NNN.jpg).

Every 30–60 minutes, per language with staged books (`ls /mnt/project-files/production/outbox/it/*.release.json`):
1. `bbprod/bin/deliver plan it --max 20` → pass its files list to device_commit_files (EPUB + cover to BOTH drives).
2. List the Mac language folder (device_list_dir or device_bash ls) into a text file; stage the Mac CONTENTS.txt;
   `bbprod/bin/deliver contents it LISTING OLD_CONTENTS NEW_CONTENTS` → it writes exactly one line per EPUB in the folder.
   Fix any "NO METADATA" line by hand, then commit NEW_CONTENTS to both drives (with expectedMtimeMs).
   Check both drives list the same EPUBs; report a mismatch.
3. `bbprod/bin/deliver confirm it NNN ...` for each book verified on both drives (marks delivered, deletes the outbox copy,
   appends the ledger).
4. Audit the batch: `bbprod/bin/gate` on each delivered EPUB (already passed at stage; re-run catches tool drift) and open 1 book
   per batch in full (cover, title page, first chapter, author page, one plate). Any defect → `q set it NNN state=prepped`
   with a note so a builder rebuilds it, and add a gate check so it cannot recur.
5. Toolkit owner: merge patches from /mnt/project-files/production/patches/, run bbprod/regress/run.sh (must print
   REGRESSION PASS), commit to branch claude/project-thread-ytg4q4 of rnttmdtg9p-droid/epub-bridge, then refresh
   /mnt/project-files/production/bbprod_latest.tgz (tar czf ... -C /home/user/epub-bridge bbprod).
6. Download pages (if Alex wants them for the language): add the batch to the current page as before.
Post one line per delivered batch ("12 Italian books delivered, CONTENTS 220 on both drives"). Never delete on the drives.
