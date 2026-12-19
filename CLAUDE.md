# ABSN Study Hub

**Quiz questions and answers: read `QUIZ-RULES.md` first** (Caroline, 4 Dec: one rule sheet for Claude and Codex; a copy is in her Google Drive as "Study Hub quiz rules - questions and answers", doc id 1WzsctcCRZgp_zQPzKp1VDIwXWX8jqkKJqeTZM-f-S0o). Every wrong choice explained, every question pointing at the exact teaching block, keys follow her textbooks, disputed keys go to her.

Caroline's study site for her ABSN program at Joyce University. Static HTML on
GitHub Pages, no build step. ~583 pages.

## Publish to `main` when the work is done

**GitHub Pages serves from `main`.** Work committed to a branch and left there
is not live, however finished it is.

So: when a piece of work is finished and verified, merge it to `main` and push.
Don't wait to be asked. Caroline asked for this explicitly after a session where
thirteen commits sat on a branch while she was about to share the site with her
classmates — the live site still showed fifteen "this recording has been removed"
notices, and she found that out herself.

Keep committing on the working branch, then fast-forward `main` and push both.

## Who this is for

Caroline is 50, has ADHD and a vision impairment, and reads this site on a phone
with everything magnified. That is not a footnote — it decides most calls:

- **Test at 390px and 320px, not just desktop.** Every diagram on the site was
  once unreadable on a phone because it was only ever checked at desktop width.
- **Tap targets ≥ 44px, text ≥ 12px** (aim higher — most body text is 16px).
- **Contrast to WCAG AA**, and composite the alpha when you measure it. Checking
  `color` against a translucent background without compositing gives wrong
  answers in both directions.
- **Nothing may scroll sideways.** Wide things (tables, diagrams) go in their own
  `overflow-x:auto` box.
- **Don't let the page jump while she reads.** Anything lazy-loaded needs its box
  reserved up front — `aspect-ratio` from the file's own dimensions.

Use the Study Hub readability rules in `AGENTS.md` for all pages and generators.

**Standing formatting rule (Caroline, 18 Dec):** Use clear indentation and concise bullets throughout all study material. Short headings, nested related details, and numbered steps for sequences make the material easier to scan at high zoom.

## The search box has its own index — rebuild it

`index.html`'s "Search everything" box loads two files: this repo's
`search-index.json` and the sibling `../NUR-198-Study-Guide/search-index.json`.
Nothing is searched live; if a page is not in the index, it cannot be found.

For a long time this repo had no index of its own, so the box searched the five
sibling sites and none of the ~583 pages here. Caroline hit that twice looking
for polycythemia.

So: **after adding, renaming or substantially rewriting pages, run**

```bash
python3 tools/build-search-index.py
```

and commit the regenerated `search-index.json` with the change.

The box forgives spelling (Caroline, 5 Nov: "broncopulmonary" found nothing though BPD is
indexed). When a search has no hits, `spellFix()` in `index.html` swaps each word that appears
nowhere for the closest word in the index (one letter off for 5–7 letters, two for 8+, ties to the
most common word) and says "showing results for …". That runs before the filler-word narrowing.

Results show a picture (Caroline, 24 Nov): `tools/resource_search.py` gives each infographic entry its
gallery preview (`i`, `iw`, `ih`) and each lecture its Drive thumbnail; `index.html`'s `thumb()` draws it in a
fixed-height box (170px, 220px on a computer) so nothing jumps. Podcasts get none. Rebuild the index after adding cards.

## A new lecture: four things, every time

Her rule, stated 28 Sep. Do all four or the lecture is only half filed.

1. **Rename it to the convention.**
   `COURSE_TermYear_Lecturer_Wk##_Day#_Description.mp4`, with `WkNA` / `DayNA`
   where the field is genuinely unknown. The `Wk` number tracks the *module*
   number - `NUR235_..._Wk13_DayNA_Renal and genitourinary.mp4` is module 13.
   Rename in Drive with `update_file`: it changes the title and **not** the
   file id, so every link on the site survives.
   **Since 25 Nov the connector refuses `update_file` on files it did not create**
   ("OAuth scopes do not allow updating this file"). So make the course-folder copy
   with `copy_file` under the convention name (that copy stays editable), link the
   original in Nursing School Videos as it is, and give Caroline the exact names to
   paste in. `NUR234_Chapter_<n>_(Source).mp4` uploads are Buhler's chapter series
   (her workbook files Chapters 6, 9 and 11 under Buhler); label them "Buhler (likely)"
   until a transcript names the speaker.
2. **A copy in `Nursing School Videos`** (`1umhFpgrpZEorxGn40iN-UKB2JNSw5cTM`).
   This is the folder that carries the link sharing, so this is the copy the
   site must link.
3. **A copy in the course folder's resources subfolder.** The tree is
   `234/235/258 Resources -> NUR 234 -> 234 resources -> NUR234 lectures`
   (`1_UD85m6A02JI2TsOE5YNdYit3lObmlKj`); 235 and 258 mirror it.
4. **Update the lecture library** - `lectures.html`, the module page, both
   module playlists, and the NUR Lecture Library workbook.

Watch for the **same lecture existing twice**, once in a shared folder and
once in `My PC / Downloads`. Link the shared copy. Downloads is not
link-shared, so a link to that copy works for her and shows "You need access"
to everyone else - which is exactly how 171 handouts sat broken unnoticed.

**Check `fileSize` before filing a "new" upload.** An identical byte count means
the same recording re-uploaded under a new name and a new id, not a new lecture -
twice now, at 138,184,233 and at 174,114,280 bytes. File it as a second copy, say
so, and never add it as another recording. It matters most when she uploads a
replacement for a video with no sound: **byte-identical means the sound did not
change either**, so that upload cannot be the fix, whatever it is called.

When she retires a recording, her workbook still names the old file until she
imports a replacement, so put the swap in `build-lecture-library.py`'s `REPLACED`
map (old id -> new id, old name, new name) rather than hand-editing
`lecture-library.html`, which is regenerated. Move the cell's **hyperlink object**
as well as its text: rewriting only `.value` leaves the old target live behind the
new label, which reads as correct and is not.

**An internal hyperlink written with openpyxl also needs `display` set**, or Google
Sheets shows the raw target where the label should be. An xlsx hyperlink stores its
target (`location`) and its text (`display`) separately, and openpyxl does not fill
`display` in from the cell value. On 3 Oct the rebuilt NUR 235 nav read `#gid=359028495`
instead of “→ Fadell” on START HERE and on all four NUR 235 tabs — 25 cells, every one
of them newly written, while the 110 untouched nav cells were fine. So after writing one:

```python
cell.hyperlink = Hyperlink(ref=cell.coordinate, location="'NUR235 Fadell'!A1")
cell.hyperlink.display = cell.value      # without this it renders as #gid=…
```

A `=HYPERLINK(url,"label")` formula carries its own label and never has this problem,
which is why the Zoom Backup rows survived while the buttons beside them did not.

## The Lecture Library workbook: she edits it, so start from the live copy

The "NUR Lecture Library" Google Sheet
(`1Jdn7vVCfwo3RzqCf03DAAXD4ylba8SC1-_rvl4zUR5M` since 6 Dec; older copies are retired; the site links `lecture-library-sheet.html`, which
redirects to the current id) is hers,
and she edits it by hand between sessions — adding chapter numbers, deleting notes
and columns she doesn't want.

So **never rebuild it from a local xlsx**. Export the live sheet first
(`download_file_content` with `exportMimeType` set to the xlsx type), diff it against
what you last uploaded, and build the new version on top of *her* copy. On 9 Sep a
diff caught three of her edits that a straight rebuild would have thrown away.

Deleting a column on one of those tabs also deletes that tab's nav buttons, which sit
in the same columns. If she has done that, tell her rather than silently putting them
back.

**You almost certainly cannot write the change back.** Drive's `update_file` only
touches metadata — there is no content update — so the only route is `create_file`
with the whole workbook as base64, which means reproducing ~46,000 characters exactly
in a tool argument. That failed twice on 9 Sep; the payload gets corrupted in transit.
It also mints a new file id, so `index.html` and her bookmarks have to be repointed.

**The site carries its own copy.** `lecture-library.html` renders the workbook as a page,
by week - she reads on a phone, where a .xlsx is useless. **It mirrors the workbook and
nothing else.** Merging in the 280 recordings that `lectures.html` has and the workbook
does not was tried on 30 Sep and reverted the same day: she asked for week 5 to be
findable, not for a second copy of the whole Lectures page. `lectures.html` is where the
complete list lives. Rebuild it from a fresh
export with `python3 tools/build-lecture-library.py <export.xlsx>`, then
`build-search-index.py`. That tool strips every pointer to the NUR Zoom Backups
workbook and any `zoom.us/rec/share` URL first: **a Zoom share URL is itself the
access credential**, so neither may ever reach the public site. It also repoints
three handouts that were linked through `cdn.fbsbx.com` at her Drive copies - those
Facebook URLs carry an expiring signature, so they rot - and it derives the count on
index.html's card rather than leaving it hand-written.

The page's markup, CSS and filter script live in `tools/lecture-library.template.html`;
edit that and the generator, never `lecture-library.html`. Since 12 Oct (Codex's usability
brief) each card shows a readable title parsed from the file name, a term badge from the
Date column ("Term unknown" when blank - never guessed from an upload date), and "Needs
verification" when her note, a merged duplicate row or a "(topic from the speech index)"
says so. One card per Drive file per section; the header counts unique video ids.

**A HYPERLINK cell is not always `=HYPERLINK("url","label")`.** When the URL itself
contains a double quote, Sheets writes it concatenated: `=HYPERLINK("...Va"&"Nitz...",
"label")`. A `("[^"]+")` pattern stops at that inner quote and matches nothing, which
silently dropped three links from the page. Parse the arguments and join the string
literals instead.

When she cannot download a file from the chat, make a small helper Sheet beside the
workbook with the rows to paste: `create_file` with `textContent` and `text/csv` works
fine and Drive converts it to a Sheet - that route is small enough not to corrupt. (The
old helpers went to the trash with the old copies on 18 Oct.)

**Clear out the old copies once she has put the new one in** (Caroline, 18 Oct: "delete the old lecture
library after I put a new one in"). Each version she downloads lands in Drive as another .xlsx
("NUR Lecture Library - 16 Oct every video added.xlsx", "NUR-Lecture-Library (2).xlsx" …), and 18 had piled
up by 18 Oct. When she says she has imported the new file, trash every older lecture-library .xlsx in her
Drive (search `title contains 'Lecture Library' or title contains 'Lecture-Library'`). Trash, not delete:
Drive keeps it 30 days. **Since 2 Dec she no longer imports** ("I would prefer it if you would always update the spreadsheet
because I don't like doing that"): upload each build as a converted Google Sheet, repoint `lecture-library-sheet.html`, trash
the previous Sheet, and give her the link. Workbook links are internal (`'Tab'!A12`), never `#gid=` URLs. Every table row
is filled edge to edge, banding spans the whole table and every border is white (`fit-workbook.py`, run last). Before 2 Dec: it is what she imports into, and
`index.html` links it. Keep the copy she just imported until the next one replaces it.

So for a small change: build and verify it locally, then either hand her the .xlsx
with `SendUserFile` or give her the click-by-click fix for Google Sheets. Nav buttons
are easiest restored by copying `D2:E3` from a sibling tab and pasting — the links and
formatting come with them.

**Every new spreadsheet goes to her with its direct link** (Caroline, 24 Nov: "As a rule, I need the hyperlink
for the new spreadsheet so I don't have to search"). After uploading an .xlsx to Drive, give her
`https://drive.google.com/file/d/<new id>/view` in the same message as the import steps, plus the link to the live
Sheet she imports into. Never just name the file.

**Every workbook row needs a clear topic** (Caroline, 25 Nov: "Need to have a clear topic", about NUR198 rows whose
File read "Week 12, YouTube capture" and whose Notes were blank). A recording filed under a second module or an
exam-prep range gets its real file name and its twin row's topic plus "(same recording as row N)"; a second row
that files a video under the wrong module is deleted, with Study by Exam pointers shifted. Check for blank Notes
before every upload.

**Every lecture tab shows Exam and Module** (Caroline, 25 Nov: "need to have the exam number and the module number across all
pages"). Recording tabs start with an Exam column, then Module (the NUR 258 tabs said "Week N"; week = module there, so they
read "Module N" now); the Exam Reviews tabs have Module second. Exams come from Study by Exam's course/module pairs. Fill both
on any row you add. The prerequisite tabs (Exam Reviews (other classes), Pharm Videos) have Class and Exam only.

**Every link says whether it is a recorded file or a link** (Caroline, 1 Dec: "on all these sheets i need to differentiate
whether or not it is a recorded file or a link"). `python3 tools/label-file-or-link.py IN OUT` relabels the Recording / Link /
Open / Other link cells: her Drive videos read "📁 Recorded file" (audio "📁 Recorded audio"), everything else "🔗 YouTube link",
"🔗 Spotify link", "🔗 YouTube playlist", "🔗 Study Hub page" ... Documents (Open PDF/Word/JPG) are left alone. Run it on every
build, before `fit-workbook.py`; write new rows with those labels. **Every table cell has a thin white border** (Caroline, 1 Dec:
"all the table cells need to have white borders"): `fit-workbook.py` draws them, header row to last entry, A to the last headed
column, and every coloured cell on START HERE.

**Rows fit their text, so keep widths with their columns** (Caroline, 25 Nov: "make the rows fit the content better"). Inserting
a column with openpyxl does not move `column_dimensions` widths; after the Exam column went in, Notes sat in a 13-wide column
and rows stood 280pt tall. Widths are now set by header (Notes 60, File 42, Item 48, Topic 55, Exam 12, Module 17 ...) and every
row's height is computed from its text (`lines x size x 1.3 + 6`, 21-400pt). Do both again after adding rows or columns.
**Since 2 Dec the table rows are uniform** (Caroline: "I need the rows to be uniform. It's a table and should be square. Wrap
text"; asked, she chose "same height, 3 lines"): `fit-workbook.py` gives every data row of a tab the height of three wrapped
lines (49.5pt at 10pt), widens Notes/Topic/File up to 95 so about nine in ten cells fit, and top-aligns a cell that still
needs more lines so its start shows. Header, title and nav rows and START HERE are still fitted. `--fit-rows` is the old way.
Since 26 Nov (Caroline: "make the text fit better across all rows and columns") that is one tool, run last on every workbook
build: `python3 tools/fit-workbook.py IN.xlsx OUT.xlsx [--report]`. It measures text in Arial's real widths (Liberation Sans),
sizes each column to hold most cells on one line (capped at 60, link columns 42, Exam/Module 30, never narrower than the header
word or a nav button above), left-aligns long-text columns, word-wraps every row the way Sheets does and sets its height.
**Calibrated to Sheets, not Excel** (her screenshots, 26 Nov: "Module 12" and "📄 Transcript" wrapped and were cut off): a width
unit is 7 px (not 7w+5), padding 12 px, text x1.1, emoji 1.45 em, link labels measured bold. Short labels (≤200 px) and link
columns never wrap. START
HERE keeps its hand-set widths. **No half-empty rows:** a row with only a note, or only Exam and Module, is a leftover; on 26 Nov two
stray NUR 235 notes sat on NUR258 Exam Reviews and four empty placeholders on NUR235 Exam Reviews. Delete them, then `fixptr.py`.

**One row per recording per course** (Caroline, 26 Nov: "deduplicate the lecture library ... Keep the most complete version").
Same Drive id or same byte size = same recording. Merge into one row (fill every column, join distinct notes, keep transcript and
PowerPoint links, prefer the Nursing School Videos link). Exam preps and exam reviews live on the course's **Exam Reviews** tab, not
also on Videos or lecturer tabs; a recording that covers two modules is ONE row "Modules 11–12" (on `lectures.html`: one card under
the first module, its title ending "· Modules 11–12" or "· also Module 13"). The same video under two *courses* stays in both.
Study by Exam keeps one row per recording per course. `wb/build21.py` does the merge; `wb/fixptr2.py BEFORE AFTER OUT` repoints
Original location (tabs Sheets has not given a gid we know, like the 25 Nov Exam Reviews tabs, get an internal link instead).
**No empty coloured rows** (Caroline, 26 Nov): no blank row inside a table and no formatted rows after the last entry
(`wb/build21d.py` removed 37,000 of them). **Row colours cover every column**: each tab's banding rule (or Sheets table) must span
column A to its last column. The Exam column, inserted at A on 25 Nov, sat outside the old B:… rules and never banded.

**Workbook tab order** (Caroline, 26 Nov: "in order by course, then by instructor, then exam reviews, then review videos").
  START HERE, Study by Exam, Sort me; then NUR 234, 235, 258, 198, 175, 125 and Pharm, each as its instructor tabs, then
  "<course> Exam Reviews", then ONE "<course> Review videos" tab; Exam Reviews (other classes) last. NUR 198/175 lectures with
  no named instructor go on "<course> Lectures (not named)". Simple Nursing, Osmosis, Klimek, podcasts, Spotify episodes,
  YouTube videos and playlists all share the Review videos tab ("You don't need to separate the review videos"); the
  Lecturer column says the source, and Spotify/YouTube rows are tagged "(Spotify)", "(YouTube)", "(YouTube playlist)" ...
  `build-spotify-library.py --xlsx` and `build-online-tabs.py --xlsx` still write separate tabs: run
  `python3 tools/fold-review-tabs.py IN OUT` after them to fold those into Review videos (it adds an "Other link"
  column for the no-Spotify MP3 and skips links already there). `build-lecture-library.py` leaves the tagged rows off
  `lecture-library.html`. Row 3 of every course tab is a nav row listing that course's own tabs (internal links, display set).

**Each course keeps its colours** (Caroline, 26 Nov: "what happened to the color coding", after a rebuild copied NUR 234's navy
  onto every START HERE block and nav button). START HERE: each course heading and its rows in that course's colours, rows
  alternating (NUR 234 0B1B36 / 24406B / 1B3057, NUR 235 06302B / 16645A / 0F4C44, NUR 258 2E0F2B / 612A5A / 4A1F45, NUR 198
  083028 / 155E54 / 0C5439, NUR 175 purple 24183F / 4A3A85 / 3B2A6E, NUR 125 123C47 / 276B7D, Pharm 3D0F1E / 7A2140). Row 3 of
  each tab: the tab you are on is in the course colour, the others light grey (EDEDED). Sheet tabs carry the course colour.
  When a script writes these cells, copy styles per course, never one cell's style for all (`wb/build22b.py`).

**No Zoom backups in the workbook** (Caroline, 26 Nov: "get rid of the zoom backup rows and tabs"). The Zoom nav buttons,
  START HERE's Zoom Backup lines and rows that only pointed at the Zoom-backups sheet are gone. Recordings that were merely
  captured on Zoom stay.

**Her short screen-recorded review videos are Osmosis** (Caroline, 26 Nov: "Those were from osmosis"). Lecturer
"Osmosis from Elsevier"; file names `COURSE_Fall2026_Osmosis_Wk##_DayNA_<topic> - Osmosis video (m-ss).mp4` (or "Osmosis
case study", "Osmosis clinical judgment case"); cards on the site read "Osmosis · m:ss".

**NUR 258 weekly lectures often never name the speaker; tell Halecka from Simmons by speech habits** (Caroline, 26 Nov: "there
are some haleka lectures in the simmons sheet"). Per 10,000 words of transcript, Halecka says "okay so" ~40 and "so again"
~20-30; Simmons says each about once. On that test the unnamed Week 7 Neuro part 1 and both Week 8 lectures are Halecka; the
unnamed Week 5 endocrine and the Week 9 and 10 lectures are Simmons, and the 12 Oct Module 7 file once filed as Simmons is Halecka
(26 Nov). Count the phrases before filing an unnamed one. LSC presenters say "okay so" ~30 but "so again" ~1.

**A name or topic taken from the speech index is a guess until the transcript is read** (26 Nov: of 25 such rows, 8 were wrong).
Two LSC "second captures" were separate sessions (peds burns, immune disorders), an "LSC" hematology session was a live class,
and a "Fuller toddler" video was a help session on maternity Chapters 9-10. When an .srt arrives for one, read it and rewrite
the row (`wb/addtr.py` links transcripts and lists the rows still marked as guesses).

**Simmons recorded nothing for NUR 258 Weeks 11 and 12** (Caroline, 24 Nov: she sent her students Halecka's
lectures). Don't search for them again. `lectures.html` and the Module 11 and 12 pages carry a `simmons-note` saying so.

## Google Drive and the Lecture Library (Caroline, 6 Dec)

**Lecture Library sharing rule (Caroline, 18 Dec):** Every video, podcast, playlist, transcript and study resource linked in the Lecture Library must open for **Anyone with the link — Viewer**. For each new or replacement Drive file, grant link-view access and verify the actual linked file before publishing. Keep link discovery off and preserve existing editors. When a third-party recording or an externally owned file cannot be shared, record the access issue and use an authorized shareable copy when available.

- **Mark Klimek has his own tab and folder.** All 24 recordings (12 full NCLEX review lectures, 12 short topic clips A–L) sit
  in `Nursing School Videos/Mark Klimek (NCLEX review)` (`1rlw3KSCZGWohF63elAt9g9ClCvwG7JXi`), named
  `NCLEX_Klimek_LectureNN_<Topic> (full).mp3` and `NCLEX_Klimek_<Letter>_<Topic>.mp3`. The workbook's "Mark Klimek" tab
  lists them (Set, #, Topic, Recording, Pairs with, Notes); its colours are amber (heading 3D2600, rows 7A4E00/5E3C00, tab and
  button 7A4E00). Klimek rows never go on a course's Review videos tab; Study by Exam keeps its per-course rows and their
  "Original location" points at the Klimek tab. `lecture-library.html` shows them in their own section (`#klimek`).
  Lectures 004, 008, 011 and 012 are copy-protected uploads: Drive refused the copy, so the tab links the originals in Review
  Materials until Caroline copies them in herself.
- **No Sort me button** (6 Dec: "get rid of the sort me button"). START HERE's buttons are NUR234 · NUR235 · NUR258 · NUR198 ·
  NUR175 / NUR125 · Pharm · Mark Klimek · Playlists · START HERE, and row 2 of every tab ends with the Mark Klimek button where
  Sort me used to be. The Sort me tab itself is still there.
- **One live Sheet.** The live NUR Lecture Library is `1Jdn7vVCfwo3RzqCf03DAAXD4ylba8SC1-_rvl4zUR5M` (6 Dec), in the NUR 258
  folder; `lecture-library-sheet.html` redirects to it. Each rebuild: export the live Sheet, change it, run
  `label-file-or-link.py` then `fit-workbook.py`, upload as a converted Sheet with a file reference, repoint, trash the old one.
- **Leave nothing loose in My Drive.** Work in the repo; upload only finished deliverables, into a folder (notes and
  cleanup lists go in `Study Hub`, `11Wo-Y9QoRELNHo1yPPoy2wFQqFrDaXt3`). Never leave build copies (`*.xlsx`, `*.html`,
  `*.py`) in Drive work folders: on 6 Dec about 45 such leftovers had to go on her to-do list.
- **The Drive connector can only move, rename or trash files it created.** Check `canTrash` / `canMoveItemWithinDrive` first;
  list everything else for Caroline in a Sheet with a direct link and the action (the 6 Dec one: "Drive cleanup – do these
  yourself (6 Dec)" in Study Hub). Check `fileSize` before copying, so the same recording is never copied twice.
- `build-lecture-library.py` rewrites ~37 other pages (playlists, back-link bars) when it runs; keep only
  `lecture-library.html`, `index.html` and `files/NUR-Lecture-Library.xlsx` from it and `git checkout` the rest.
- **Every playlist page has the Study Hub bar and the up arrow** (Caroline, 6 Dec). The playlist generators drop both: run
  `wire-back-links.py` and `wire-top-arrow.py` after them.
- **Files the connector cannot touch are tidied by a script on her PC** (Caroline, 8 Dec: "sort out these individual
  files and delete what is not necessary or put it in some folder"). Put a plain-text `.ps1` in `Study Hub` (it syncs to
  `G:\My Drive\Study Hub\`), matching files by exact name, only directly in the folder it means; it lists the actions, waits
  for Enter, moves with `Move-Item` and deletes to the Recycle Bin (Drive keeps them 30 days). Give her the drive-letter-loop
  Command Prompt line in a code block, as for transcription. When she has run it, check Drive and trash the script.
- **Every page Codex builds gets the standard Study Hub bar and the up arrow - never a home-made "Study Hub" button**
  (Caroline, 6 Dec, about `mark-k/index.html`: "fix this so it has the up arrow ... make the study hub button in the usual
  style since this one is confusing"). The usual style is the `nav.absn-back` bar (🏠 Study Hub plus the parent guide, top and
  bottom of the page) from `tools/wire-back-links.py`, and the purple ⬆ button from `absn-top.js` via `tools/wire-top-arrow.py`.
  A generator that writes pages must not draw its own Study Hub link; it runs those two tools on its own folder after writing
  (`--only <folder>/`, so other pages' bars are not reshuffled) and strips their parts back out before its `--check` compares,
  as `tools/build-mark-k.py` does. Check a new page at 390px for both before publishing.

## Image tooling: install it, don't assume it is missing

Nothing image-related is preinstalled — no PIL, no ImageMagick, no `cwebp`, no
`sharp`. On 20 Sep that was read as "this environment cannot resize images" and
eight infographics shipped with no thumbnails. That was wrong: **PyPI is
reachable, so `python3 -m pip install Pillow` works and takes seconds.** Check
by installing, not by looking for what is already there.

**ffmpeg is one pip install away too.** `python3 -m pip install imageio-ffmpeg`
gives ffmpeg 7.0.2 via `imageio_ffmpeg.get_ffmpeg_exe()`, which decodes H.264/AAC
— unlike the bundled Chromium. That makes two things possible that earlier
sessions wrote off as impossible here:

- **Identify a recording by looking at it.** `-ss <sec> -i f.mp4 -frames:v 1 out.png`
  pulls a frame; a title slide or a shared screen names the module outright.
- **Test for missing audio objectively.** `-af volumedetect -f null -` prints
  `mean_volume` and `max_volume`; **both at `-91.0 dB` means digital silence.**
  Two of her Sep 17 clips measured exactly that.

Board previews live in `img/previews/` and the full plate in
`img/infographics/`. The convention is **longest edge 760px, WEBP quality 82** —
cap the *longest* edge, not the width. Most of these plates are portrait, and
capping width instead makes a 760x1075 preview that is **40% heavier** than the
rest of the folder (88 KB against a 29-56 KB median):

```python
im = Image.open(src); W, H = im.size
sc = min(1.0, 760 / max(W, H))
im.convert('RGB').resize((round(W*sc), round(H*sc)), Image.LANCZOS) \
  .save(dst, 'WEBP', quality=82, method=6)
```

**The gallery card's `<img>` must point at the preview and its `<a href>` at the
full plate.** 105 Simple Nursing cards had both pointing at the full file, so
`infographics.html` was serving 11.8 MB of full-size artwork as thumbnails.

Study pages keep the **full-size** image — that is where she reads the detail.
Only the gallery on `infographics.html` uses previews.

## Local testing

```bash
python3 -m http.server 8899          # then drive it with Playwright
```

Playwright: `import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs'`
with `executablePath: '/opt/pw-browsers/chromium'` (the versioned folder name changes between sessions).

This Chromium has **no proprietary codecs** — H.264/AAC video cannot play or even
load metadata here. Don't diagnose an mp4 as broken on that basis; check the
container directly instead.

## Lecture videos cannot be transcribed from a remote session

The Drive connector only returns files up to about 4 MB; anything bigger drops
the connection ("session expired"). Every lecture is 30 MB to 600 MB, and
drive.google.com and huggingface.co are refused by the egress policy, so there is
no other way to fetch the bytes. (PyPI and GitHub release assets are reachable —
sherpa-onnx plus the Parakeet model run here at about 9x real time — but nothing
can feed them a lecture.)

So transcription runs on Caroline's PC: `TRANSCRIBE_MISSING.bat` and
`TRANSCRIBE_LIST.txt` sit in the Drive "Nursing School Videos" folder, use
whisper.cpp small.en, and write each `.srt` next to its video. Those `.srt`
files sync back and are small enough to read from here. The list holds the 30
Fall 2026 recordings that had no transcript on 20 Sep 2026; add lines to it
(folder name first, one file per line) to queue more.

**Give her the Command Prompt line as text in the chat, every time** (Caroline, 24 Nov: "I need the text to copy it
... as a rule ... less steps for me"). Paste the whole one-liner in a code block in the reply; never only link the
`TRANSCRIBE - copy this line into Command Prompt.txt` file. On 24 Nov the list was rebuilt from a full inventory of the
folder: 546 untranscribed videos, current-term NUR first, prerequisite classes last; byte-identical copies, playlist
`Media` copies and anything with an .srt/.vtt/.txt of the same name anywhere in the tree left off. Old lists and
scripts live in `_Old transcribe lists and scripts`. Files synced up from her PC cannot be moved by the connector
("caller does not have permission to move") - rename them, don't plan on moving them.

**A faster run that needs no list** (25 Nov): `TRANSCRIBE_ALL_FASTER.ps1` in Nursing School Videos scans every folder for
videos with no `.srt/.vtt/.txt` of the same name, does byte-identical copies once, puts NUR 234/235/258 first, and runs
whisper with up to 8 threads and greedy decoding (`-bs 1 -bo 1`, about twice as fast as the default 5-way beam search). Videos
renamed after they were transcribed are listed in `ALREADY_TRANSCRIBED.txt` beside it; add names there when you rename one.
Her line for it: `for %D in (G H I J K L M N O P Q R S T U V W X Y Z D E F) do @if exist "%D:\My Drive\Nursing School Videos\TRANSCRIBE_ALL_FASTER.ps1" powershell -NoProfile -ExecutionPolicy Bypass -File "%D:\My Drive\Nursing School Videos\TRANSCRIBE_ALL_FASTER.ps1"`.
Run it instead of TRANSCRIBE_MISSING, never beside it (both would take the same video). Measured 26 Nov: 7.6x real time
(old script 2.3-3.7x). v2 ignores 0-byte transcripts; v3 adds Silero voice detection (`--vad --vad-model`, model from
huggingface into `%TEMP%\claude_whisper`) and falls back to a plain run if that produces nothing. Her laptop is an AMD Ryzen AI 7
445 with Radeon 840M graphics: no NVIDIA, so no CUDA build.

The only way to peek inside a video from here is Drive's speech index. It
answers match / no match only, never the words, so name guesses made that way
should say so in the file name.

**Use `fullText contains 'term'` on its own** (narrow it with
`mimeType = 'video/mp4'`, never with a title clause). ANDing it with
`title contains '...'` **silently discards the fullText half** and returns every
file that matches the title — proved on 23 Sep with the nonsense term
`zzqxwmplf`, which came back with the whole folder, including two clips that are
digitally silent. A bare query does work: `'hypersensitivity'` returned the NUR
258 Module 3 clip and `Wagner M3D1.mp4`. It pages out past 100 results though, so
a *non*-match proves nothing — never name a file from an absence.

And there is no way at all to fetch a video the connector will not serve:
`drive.google.com` and `drive.usercontent.google.com` both come back **403 at the
egress proxy**, so a file over about 5 MB cannot be downloaded, compressed, timed
or sampled here. The only route for those is `TRANSCRIBE_LIST.txt` below.

## Traps this codebase has already sprung

- **`font: 900 .8rem inherit` is invalid CSS.** The shorthand needs a real family
  and `inherit` is not one, so the browser discards the whole declaration. 435
  buttons across 332 files were silently rendering at 13.3px Arial 400. Use
  longhand.
- **`absn-hidebar.js` moves sticky bars into the off-canvas menu.** It once
  swallowed the infographic board's search box, hiding a working feature
  completely. Bars containing a form control are now left alone; anything else
  can opt out with `data-absn-keep`.
- **A `1fr` grid track's minimum is its content**, so a wide child stretches the
  whole grid and pushes the page sideways. Use `minmax(0,1fr)`.
- **Long medical words** (Glomerulonephritis, Hyperaldosteronism) overflow their
  headings on a narrow screen without `overflow-wrap:break-word`.
- **Root-level `NG-*.html` pages are redirect stubs** to the real page in
  `essentials/`, `pharm/`, `mh/` etc. Don't edit them as content, and don't
  "fix" a `../drug-guide/` link — that's a real sibling Pages repo of hers.
- **Verify against the rendered page, not the source.** Several bugs here looked
  fine in the HTML and were wrong in the browser.
- **Every module page carries a generated "Visual references" slot** (`data-slot="visual"`)
  built from the cards in `infographics.html` by `python3 tools/wire-module-visuals.py`
  (it also writes the `details.modvis` panels on `nur234.html`/`nur235.html` and the
  slots inside `nur258.html`). Never hand-edit those blocks: add or re-tag the card in
  the gallery and re-run the tool, then `refresh-module-info-counts.py`. The slot opener
  must stay exactly `<div class="slot filled" data-slot="visual">` - the info counter
  bounds its count at that opener.
- **Every Visual references card carries a closed "Preview here" and a "New tab" link**
  (Caroline, 7 Oct). `wire-module-visuals.py` writes them; `absn-vprev.js` builds the
  Drive `/preview` iframe or the full plate only when she opens one, inside a box that
  already has its height. The "Lecture slides" deck cards (`tools/wire-module-decks.py`) carry the
  same pair since 11 Oct, with Drive's thumbnail standing in when a deck has no preview of its own;
  that slot ends at `<!-- /deck -->`. The visual library's search-and-filter block is a closed
  `details#igfold` for the same reason, so `refresh-infographic-counts.mjs` opens it
  after every reload before it can click a chip.
- **Every Simple Nursing handout link has a closed "Preview here" beside it** (Caroline, 7 Oct):
  the `snsrcl` button on ~261 NG pages and the `a.igcard.pdfh` handout grids on the module pages.
  `python3 tools/wire-sn-previews.py` writes them (`--check` to verify) and generates
  `absn-vprev.css` from the Visual-references block of `absn-adhd-enhanced.css`, because the NG
  pages don't load that stylesheet. It opens Drive's `/preview` viewer, not `img/previews/sn-*.webp`:
  those are 537x760 thumbnails, too small to read. Re-run it after adding handout links.
- **Modules 1–7 of NUR 234, 235 and 258 carry Codex's "reader" layer** (7 Oct, presentation only).
  `assets/modules-1-7/reader.js` runs after our helpers and adds the "Choose one place to start"
  panel, list runs, named Show-more labels, phone table cards, and swaps the old diagrams for new
  illustrations plus companion pages in `assets/modules-1-7/visuals/`. The page source is untouched
  underneath: `python3 tools/wire-module-reader.py` writes the additions (CSS link, `sr-module` body
  class, `data-sr-inline` markers, `#sr-config`, script) from `tools/module-reader-data.json`;
  `--check` verifies, `--remove` rolls the layer off. Never hand-edit those markers. Each replacement
  carries its image's `w`/`h` so the box is reserved before it loads; keep that if you add one.
- **The same new illustrations replace the old diagrams everywhere else** (8 Oct): later modules,
  NG pages, hubs and gallery cards. `python3 tools/wire-diagram-swaps.py` swaps them in the source
  from the reader's replacement map (`--check` to verify). To fix a picture, replace the file under
  the same name; every page follows. Companion pages' label panels are tidied into bullets and
  subheadings by `python3 tools/tidy-companion-labels.py`; run it on any new companion page.
- **DI sodium is "HIGH — hypernatremia" in all her sources** (ATI Med-Surg ch. 77, Maternal-Child
  ch. 48 p. 1366, NUR 258 EndocrinePrt1 slide 51, NUR 235 endocrine lecture). "May be normal"
  stays a side note only.
- **Module pages open folded.** `absn-fold.js` (last script on every module page) wraps
  each direct child of `.modbody` / `details.mod > .body` in a native `<details class="fold">`
  *inside* the child, so the direct children - which `absn-focus.js`, `nur258-module.js` and
  the wire tools all key on - are unchanged. Spotlight, One bite, search hits, `#anchors`
  and print re-open what they point at. Nothing is persisted: closed on every load is the
  point, and the Open-all bar is the escape hatch.
- **Course pages open folded too** (Caroline, 15 Oct: "collapse all sections and put the games near
  the top"). `absn-cardfold.js` (loaded last on nur234/nur235/nur258) turns every `.mcard`, `.atlascard`
  and Codex `.ple-*` panel that is not already inside a `<details>` into a closed `details.cfold` built
  *inside* the card, so ids and classes stay put. A `#id` link, the page search and printing open
  folds. Its summary is block flow on purpose: a robot floats right in the first card, and a flex
  summary shrank beside it and split "Modules" mid-word. Game cards live in `section#practice-games`
  just under the exam jump on nur234/nur235, never inside an exam band.
- **The homepage, quiz page and gallery quote totals that nothing wrote.** "5,614
  questions" and "306 graphics" on index.html sat a hundred and nine hundred off
  the real figures until Codex's audit on 6 Oct. `python3 tools/refresh-site-counts.py`
  now rewrites every static copy from the quiz bank and the gallery cards
  (`--check` to verify); run it after adding questions or cards, alongside
  `node tools/refresh-infographic-counts.mjs` for the per-chip numbers.
- **A recording carded under two modules counts once** (24 Nov). Since 26 Nov such a recording has ONE card, under the first
  module, titled "· Modules 11–12"; the counting below stays as a guard. (Before that, an exam prep covering M11 and M12 was carded
  in both module blocks on `lectures.html`); `refresh-nav-counts.py` counts distinct `<a class="rec">` links for the
  course and site totals, and `build-lsc-coverage.py` counts distinct Drive ids for its session totals. A module's own
  "N recordings" heading still counts every card in it. Counting cards had put NUR 258 four over.
- **Questions written from lecture transcripts** carry a `src` naming the recording ("NUR 258 Exam 5 review session
  recording (24 Nov)", "NUR 258 Week 12 lecture (Halecka, 19 Nov): ..."). Read the `.srt` from Drive, key the textbook
  where the speaker disagrees (Halecka called trichomoniasis fungal and heat-stroke sodium low; neither went in), and
  add each question to all of its copies: the course quiz, the module bank (`nur258-qbank.js` or the NUR 235 module
  page's `#qbank`) and the Mega Quiz, then `build-quiz-pointers.py --compile`.
  On 1 Dec all 582 transcripts were scrubbed for questions a speaker asked or flagged "on the exam": 1,019 went in (NUR 198 231,
  Mega Quiz only; 234 305; 235 219; 258 264), each with a `src` naming the recording and an explanation per wrong choice.
  Misfiled recordings were filed by content (an LSC adult GI session under NUR 198, prenatal sessions under NUR 234).
- **A module page's slot counts are hand-written and drift.** `lectures`,
  `mindmap` and `alt` stay right because scripts write them; `info` had no
  writer, so three pages disagreed with their own cards — module 4 said 7 against
  10. Run `python3 tools/refresh-module-info-counts.py` after adding a card.
  Module 12's `info` count is deliberate: no cards, one inline triage table, so
  the tool skips any slot with nothing to count.

- **NUR 258 Module 6 is Codex's light study layout, not the dark module template** (7 Oct).
  Its eight guides and quiz live in `assets/module06/`; the site's own sections (mind map,
  decks, lectures, infographics, Visual references, ALT) sit inside `<section id="site-extras">`
  so the wire tools still find their slots. Those sections are styled by
  `assets/module06/site-sections.css`, a copy of the module stylesheets scoped to
  `#site-extras` - regenerate it after changing `nur258-module-base.css`,
  `absn-adhd-enhanced.css` or `nur258-module-overrides.css`:
  `python3 tools/scope-css.py '#site-extras' assets/module06/site-sections.css nur258-module-base.css absn-adhd-enhanced.css nur258-module-overrides.css`.
  Caroline asked for those sections to stay when Codex's replacement dropped them.

- **Pages Codex builds arrive on a light "paper" theme; the site is dark and jewel-toned.**
  Caroline wants them to match (7 Oct). Codex now ships its own dark theme: `assets/jewel/jewel.css`
  linked LAST plus `<body class="absn-jewel">` (Burns pages, Burn Clinic, NG-287, NG-289, Module 6).
  Its rustic robots and the medical mosaic live in `assets/jewel/` as WEBP; `assets/burn-learning.js`
  builds `rustic-<id>.webp` paths from that folder. When a Codex page arrives, re-apply our fixes on
  top of it: relative links instead of `https://arnold7777777.github.io/...`, WEBP image paths, and
  Module 6's `#site-extras` section and resources list. When committing while a helper agent edits
  files, stage paths explicitly: a blanket `git add -A` on 7 Oct published half-finished clinical edits.

- **Playlists open in VLC on Android and iPhone, and NUR 234's carry Spotify** (Caroline, 1 Dec: "nur 234 playlists be able to
  open in vlc on android and iPhone and on Spotify where applicable"). `tools/build-exam-video-playlists.py` writes every
  `*-instructor-lsc-exam-playlists.html` from `tools/exam-video-playlists.json`; each playlist row carries "📱 Open in VLC
  (Android)" (an `intent://…;type=audio/x-mpegurl;package=org.videolan.vlc` URL) and "📱 Open in VLC (iPhone)"
  (`vlc-x-callback://x-callback-url/stream?url=`); `player.js` puts the phone's own button first, in orange. A plain
  `.m3u` link only downloads on a phone. A collection with `"spotify_class"` gets a "Learn Nursing 101 on Spotify" fold per
  exam (`#<exam>-spotify`) from `tools/spotify-episodes.json` by module, plus a `-podcast.m3u` of the episodes' feed MP3s.
  Edit the JSON and re-run the tool, never the pages. `playlists.html` is hand-written; its NUR 234 entries carry both
  buttons statically. Every video in a playlist must be link-shared (all 130 NUR 234 ones were, 1 Dec), or VLC gets a
  sign-in page. The workbook links the page section (Sheets cannot open `intent://`).
  The generator drops the back-link bars and the up arrow, so run `wire-back-links.py` and `wire-top-arrow.py` after it.
  NUR 234 Exam 4 has separate Buhler, Kaiser, LSC, Simple Nursing and Osmosis lists (`splits` in the JSON; Caroline, 1 Dec).
  Then run `build-recording-transcript-links.py` (no argument) too: the generator and `build-lecture-library.py` both drop the
  other session's "Recording transcripts" links, and that tool puts them back from `tools/recording-transcript-links.json`.
  **It rewrites ~60 other pages too** (module pages, module-stories, dr-k-pearls, playlists) and strips later hand fixes
  there (overflow-wrap styles, back-bar CSS) and reformats its JSON (3 Dec). After a lecture-library-only rebuild, keep
  only `lecture-library.html` from it and `git checkout` the rest.
  `nur258-nur198-review-playlists.html` (Caroline, 1 Dec) holds NUR 258 final-only Simple Nursing and Osmosis lists, all Simple Nursing
  and all Osmosis for NUR 258 + 198, all Wagner (198), all Halecka (258) and all LSC (198 + 258); a track can start partway
  into a file with `"start"` (seconds, written as VLC `start-time`). NUR 258 Simple Nursing uses the cleaned normal-speed copies.
- **Every "NG-###" a page mentions is a link** (Caroline, 29 Oct: she tapped NG-190's "This page in
  the batch" rows and nothing happened). `python3 tools/wire-ng-xrefs.py` wraps each mention in `a.ngx` (and
  turns a batch row into one 44px `a.ngx-row`) pointing at the real page - topic folder first, a root
  `NG-*.html` only when it is not a redirect stub. `--check`, `--remove`, `--list`. Run it after adding or
  renaming NG pages; never hand-edit the links or `#ngx-css`. Every number on the site has a page except
  NG-268, which NG-048 covers itself.
- **No empty cards** (Caroline, 3 Dec: "delete empty cards and make sure they don't point to anything"). A card that
  renders as a title with nothing under it is deleted, not left as a placeholder; 14 NG-page picture cards whose diagram
  never arrived went that day. Before deleting one, check `tools/quiz-pointer-precise.json`, `tools/quiz-pointers.json` and
  `guide-pointers.json` for its id and repoint (or `none`) any question aimed at it. A module-page `vcard` holding only an
  `<h5>` is a label for the steps right under it (the four stages, cord prolapse, shock stages, decontamination): keep it.
- **A memory tip keeps its own drawing** (Caroline, 3 Dec: "put the picture with the memory tip"). Codex's 24 Oct graphics
  resend (a2382800) and the 23 Oct shock/neuro redesigns (eb2d2aa8) swapped 1,466 drawn diagrams for about one topic picture per
  page, leaving 325 cards with a heading and a 🧠/⚠️ tip and no drawing (NG-071's "four tracings" had no tracings). Asked, she chose
  "its own original": `python3 tools/restore-tip-drawings.py` puts back the exact SVG that sat above each tip, from before those
  commits, inside `<div data-tip-drawing>` (`--check`, `--list`; ids de-duplicated, "APE To Man"/"All Pigs" become "All People
  Enjoy Time Magazine"). The new topic pictures stay. A new picture never replaces a specific drawing again. absn-diagrams.js
  gives each wide drawing its own swipe box so the smallest label is 12px; a page that does not load it (NG-158 did not) shows
  2-4px labels, so load it on any page with an inline SVG.
- **No "APE To Man"** (Caroline, 29 Oct: "exactly zero references", unless it is printed on a Simple Nursing
  handout). The heart-point mnemonic on this site is "All People Enjoy Time Magazine".
- **Codex's 30 Oct layouts are hand-built; the old generators must leave them alone.** Module pages now
  carry `<div class="slot filled vr-index" data-slot="visual">` (Visual references sorted by topic, no
  generator): `wire-module-visuals.py` skips any page or NUR 258 hub module that has it. Without that
  check it wrote a second Visual references slot onto 42 pages. Simple Nursing links now show a first-page
  picture (`figure.sn-inline`, `assets/simple-nursing/previews/<id>.webp`, `absn-sn-inline.js`) with
  "Read the full PDF here" under it, or point at a card lower down (`a.vnew`); `wire-sn-previews.py`
  keeps both. A new handout gallery card still goes in `infographics.html` with a 760px `img/previews/` preview.
- **The Learn Nursing 101 podcast lives on its own pages** (Caroline, 31 Oct: "on their own page per
  class and organized by class, exam, module. I don't want them on the same page as ones that I have the
  full copy of"). `spotify-nur125/198/234/235/258/pharmacology.html` are written by
  `python3 tools/build-spotify-library.py` from `tools/spotify-episodes.json` (260 episodes from the show's
  public RSS feed and Spotify for Creators profile, each given a class and module by topic); `--xlsx IN OUT`
  adds a "<class> Spotify" tab per class to a copy of her workbook. `build-lecture-library.py` skips any tab
  ending " Spotify", so they never reach `lecture-library.html`; never card them on `lectures.html` either.
  Move an episode by editing the JSON, never the pages.
  **No Spotify? YouTube** (Caroline, 24 Nov: "would also like a sheet with youtube links since not everyone has
  spotify"). The show is not on YouTube. Each episode in the JSON carries `youtube` (a same-topic video from a nursing
  teaching channel, checked by hand; textbook-chapter episodes use Last Minute Lecture's video for that chapter) and
  `audio` (the episode's own MP3 from the public feed, plays in any browser). The pages show both under each episode;
  `--xlsx` writes a "<class> YouTube" tab beside each Spotify tab and leaves her Spotify tabs (with their "Listen"
  column) alone. `build-lecture-library.py` skips " YouTube" tabs too. Since 26 Nov those tabs are folded into each
  course's one "Review videos" tab (`tools/fold-review-tabs.py`), START HERE lists each course's own tabs in order, and
  the Zoom-backups cell is gone.
- **The "<class> Online" workbook tabs** (Caroline, 24 Nov: "look for youtube and spotify playlists about the nursing
  courses ... a separate sheet ... for each course ... esp stuff about textbook chapters"). NUR175/198/234/235/258 Online
  are written by `python3 tools/build-online-tabs.py --xlsx IN OUT` from `tools/online-playlists.json`; `--verify` re-checks
  every link live (YouTube playlist page, Spotify page) and refreshes title, channel and size. Her textbooks come first:
  Last Minute Lecture's chapter-by-chapter series for Brunner & Suddarth 15th and Pillitteri 9th (its chapter 1 is
  Pillitteri's "A Framework for Maternal & Child Health Nursing"); no Videbeck series exists, so NUR 175 gets Varcarolis
  with a note saying so. `build-lecture-library.py` skips tabs ending " Online" like " Spotify". Edit the JSON, never the
  tabs. YouTube refuses the odd request at random, so a link only counts as dead after three tries.
  Exam and Module are the first two columns (Caroline, 25 Nov: "please put the test and the module"), from each
  entry's `exam`/`module` in the JSON; module names match her YouTube tabs, a whole-course link reads "All exams" /
  "All modules".
- **Every page has the up arrow** (Caroline, 11 Nov: "make all the stuff have up arrows"). The purple
  back-to-top button comes from `absn-hidebar.js`, or `absn-top.js` where hidebar is not loaded; ~230 Codex
  pages (study-reviews, transcripts, pediatric-visuals, visual-mnemonics, course-materials, modules-1-7
  companions, more/, new neuro/, arcades) had neither. `python3 tools/wire-top-arrow.py` adds the tag
  (`--check`, `--list`); the four page generators carry it in their templates. `build-simple-exams.py` and
  `build-lecture-transcripts.py` drop the back-link bars when they rebuild, so run `wire-back-links.py` after them.
- **`AGENTS.md` is the rules note for Codex** (Caroline, 31 Oct: "leave codex a note with your rules"). Codex reads
  it automatically. Keep it in step when a rule here changes. Codex's 31 Oct edit re-saved pages through an
  HTML serializer (attributes reordered and lower-cased, `data-x=""`, `/>`), so the wire tools now match their
  own blocks in any attribute order: `wire-module-reader.py` by SVG attribute set,
  `wire-arcade-cards.py` / `wire-sn-previews.py` with order-free patterns, and
  `wire-module-visuals.py` finding a module row by `href` anywhere in the tag. It skips modules with no
  row, which are Codex's review sections for NUR 234 M8–14. Keep new patterns attribute-order-free.
  `wire-module-decks.py` got the same fix on 2 Nov: its slot opener in either order, the hub's `data-m` tag read
  whole, Codex review modules skipped on the hub, and course-page links compared after `html.unescape` -
  the re-save had turned `&#128202;` into a literal 📊, and an exact match would have doubled 20 links.
  `wire-back-links.py` too (3 Nov): its class-first patterns missed the re-saved bars and added a second bar on
  33 pages (two "Study Hub" buttons stacked, which Caroline caught). Its `TOP`/`BOT`/`CSSRE` are order-free now.
  `build-lsc-coverage.py` too (4 Nov): the module blocks on `lectures.html` now open with `data-exam` before `class`,
  and its class-first pattern had been reporting 0 sessions for NUR 234, 235 and 258 (67 are filed).
  After any such fix, sweep every page for doubled generated blocks before publishing.
- **The pointer under a quiz question goes to her guides, never to a page made for the quiz** (Caroline,
  24 Nov: "Instead of this button, I would like there to be a pointer to a location in the guides that teaches
  about the exact item on the questions, preferably an already-established infographic, not the ones created
  for the quiz. The infographic needs to be very closely related"). Codex's `assets/quiz-study/links.js` used to
  add "Open illustrated review" to ~8,600 questions, opening `study-reviews/quiz-topics/review-XX.html`. It now
  reads `assets/quiz-study/guide-pointers.json`, written by `python3 tools/build-quiz-pointers.py --compile`
  (`--check` verifies every page and `#anchor`). Order: the question's hand-set `card`, then the decision in
  `tools/quiz-pointers.json` (helpers read every question on 24 Nov against the gallery cards of kind
  infographic/sn/visual and the headed guide sections in `search-index.json`), then the module page it is filed
  under; no close match and no module means no pointer. Before she answers the link reads "Where this is
  taught"; the name shows only after, because it can give the answer away. Fix a wrong pointer in
  `tools/quiz-pointers.json` (`[kind, href, name, where]` or `null`) and re-compile. `--candidates DIR
  --only-missing` shortlists questions that have no decision yet. `absn-lesson-links.js` is no longer loaded by
  any page; the tool only borrows its `MODULE` map. The quiz-topics pages are still there, just unlinked.
- **"Where this is taught" lands on the exact block, not the top of a page** (Caroline, 3 Dec: "make sure the questions
  precisely point to the specific teaching"). Three layers:
  1. `python3 tools/wire-section-anchors.py` gives every card, figure and h2-h4 on the hand-written guide pages (NG
     pages, pediatric-visuals, visual-mnemonics) a stable slug id. On module pages it anchors only the study boxes
     (`div.mcard`, the notes/course slots), never a wired slot. `--check`, `--list`. Run it after adding a guide page.
  2. `tools/quiz-pointer-precise.json` narrows each pointer to its block. `python3 tools/refine-quiz-pointers.py
     --review DIR --courses NUR234,...` writes batches for helpers (question, answer, the page's blocks); `--ingest DIR`
     folds their answers (`id`, `path#id` on another page, or `none`) back. A `none` removes the pointer, per the
     24 Nov rule, and `--gaps` lists those questions as teaching gaps. Automatic picks by word overlap were graded only
     50% right on 3 Dec, so `--auto` is not used; helpers read every question.
  3. `absn-fold.js`, `absn-hidebar.js` and `absn-top.js` settle on the `#target` again after load, because pictures
     loading above it pushed it 700-900px down.
  That first pass only reviewed questions that already had a link, and 5,470 were never checked (her screenshots, 3 Dec).
  A link counts as checked only when its id is in `tools/quiz-pointer-precise.json`. `refine-quiz-pointers.py --review DIR
  --unreviewed` batches every question that is not there (with candidates for questions with no link); all 11,385 were then
  reviewed by helpers. After adding questions, run `--review --unreviewed` and give them a precise pointer the same way.
- **A quiz question no guide teaches gets its teaching written, not a dead link** (Caroline, 3 Dec: "look at the textbooks and
  the google" / "look for a scholarly source on google"). On 3 Dec helpers wrote 371 cards for the 552 questions
  `refine-quiz-pointers.py --gaps` listed, each on the guide page for its topic, copying the markup of the card before it, with a
  `<small>Source: …</small>` line: her textbooks first, then scholarly sources only (StatPearls / NCBI Bookshelf, PubMed / PMC, CDC,
  AAP, ACOG, NIH, FDA labels), never Healthline, WebMD, Nurseslabs or Wikipedia. Brunner and Kozier in her Drive are scanned (no
  text); Drive returns ATI Med-Surg only to about the neuro unit. Inserted cards carry `data-gap-card="<the id they follow>"`.
  Brief: `tools/gap-teaching-brief.md`; insert and point: `python3 tools/insert-gap-cards.py answer-*.json` (re-runnable; it
  places a card after a generated `<!-- pv-study -->` row, refuses redirect stubs and generated blocks). A source that disagrees
  with the key gets no card: the question goes to her. Inside a card, keep `span.vnum2`/`.mono` pills to the number only - they
  do not wrap, and a sentence in one pushed nur235-m8 sideways.
  A card may carry a drawn infographic (Caroline, 3 Dec: "You can make an infographic if needed. Just make any graphics as
  detailed as possible"): an inline SVG under its heading, every label and value the teaching needs, labels >= 14 in viewBox
  units, no overlaps, on a page that loads absn-diagrams.js. Rules in `tools/gap-teaching-brief.md`.
- **Every quiz question links to its review material** (Caroline, 4 Nov: "This doesn't have a thing to click
  to find the review material"). `absn-lesson-links.js` adds the link under "Why" in this order: the question's
  own `card`, the `LESSON` topic map, a hub search for the topic, then the **module it is filed under**
  (`MODULE['NUR235:8']`, from the card's `data-mod`, which the three course quizzes and the Mega Quiz set), and
  last the body-system shelf. 256 course-quiz questions had no topic and no card and showed nothing until the
  module floor went in. Add a module page and its `MODULE` entry together.
- **Every page has a way back** (Caroline, 7 Oct: "you can get back to the study hub and the main
  study guide page for whatever subpage you are on"). `python3 tools/wire-back-links.py` writes a
  `nav.absn-back` bar at the top and bottom of all ~553 pages: Study Hub plus the parent study
  guide, worked out from which module page links to it, then the gallery card's course/module tags
  (NUR 125/175/198 cards point to those sibling sites), then the folder index. `--list` shows the
  choice per page, `--check` verifies. Run it after adding or re-linking pages; never hand-edit
  the bars. `absn-hidebar.js` reads the first parent link for its drawer's course button.
- **Codex's game arcades** (8–9 Oct): `games/early-module-arcade.html` (Modules 1–3, `assets/early-module-arcade/`),
  `games/module-arcade.html` (Modules 4–7, `assets/module-arcade/`) and `games/later-module-arcade.html`
  (Modules 8–14, `assets/later-module-arcade/`), one room per module in all three courses, progress in
  `localStorage` (`absn-early-arcade-v1:` / `absn-arcade-v1:` / `absn-later-arcade-v1:`).
  Each module page carries a "Play this module" card written by `python3 tools/wire-arcade-cards.py`
  from `tools/arcade-card-map.json` (`--check`, `--remove`); never hand-edit the cards. Course pages load
  only the scoped `module-card.css`, never `arcade.css`. The case questions are the course quiz keys
  verbatim; the matching and visual items are Codex-written and were checked against the textbook rule.
  Fix an item in `data.js`/`challenges.js` by its `id` and keep the id, or her saved progress detaches.
- **Codex's Nines Navigator** (13 Oct) is the single-file `games/rule-of-nines-game.html`, built from
  `tools/rule-of-nines/src/`: edit there, then `node build.cjs` and `node tests.cjs` in that folder and copy
  the rebuilt page to `games/` (the "Study Hub minimums" block at the end of `src/style.css` holds the 12px/44px
  fixes). Its values match NG-146's adult chart. Cards on NG-146 and NUR 258 Module 4 are hand-written
  `section.absn-arcade-card nines-card`, which `wire-arcade-cards.py` leaves alone; so is Insulin Clock's.
- **`nur234-flashcards.html` is generated** (20 Oct) from `tools/nur234-flashcards.json` by
  `python3 tools/build-nur234-flashcards.py` (`--check` to verify): Caroline's Quizlet set for NUR 234
  Exam 2, the written-answer cards only. That set's multiple-choice and true/false items are in the
  quizzes (`src` "Caroline's Quizlet set, NUR 234 Exam 2 (20 Oct)"). A card changed to follow her
  textbooks carries a `note` saying so; keep it. Edit the JSON, never the page, then rebuild the search index.
- **Click-a-column grid questions** (Caroline, 24 Nov: "can you make it a click a column"). `nur258-quiz.html` and
  `super-mega-quiz.html` carry a `matrix` NGN type beside matching/bowtie: `{"type":"matrix","stem":"<p>…</p>",
  "cols":["Associated","Not associated"],"rows":[{"text":…,"answer":0}],"why":…}`, a real radio table, one 44px cell
  per column, graded per row, with her pick and the right column marked after Check. A "Click a column" Style button
  filters them. `nur258-qbank.js` (the module-page quizzes) has no NGN renderer, so it keeps a select-all copy.
  `build-quiz-pointers.py` reads a matrix item's `stem` as its question text.
- **Quiz text carries no `<p>`** (Caroline, 25 Nov: the Mega Quiz showed "<p>Which event is an internal disaster for a
  hospital?</p>"). The 103 transcript questions of 24 Nov were wrapped in `<p>`; the Mega Quiz's `rich()` and
  `nur258-module.js`'s `questionHtml()` escape every tag outside b/i/em/strong/u/mark/sup/sub/small/br/`span class`.
  Both now drop a stray `<p>`, but keep question text plain anyway (course quizzes put it inside `<p class="qtext">`).
  `python3 tools/check-quiz-markup.py --check` after adding questions.
- **Every lab value in a quiz shows its normal range, and every °C its °F** (Caroline, 3 Dec: "make sure the quizzes show the
  normal values for things and show what the fahrenheit conversion is"). `python3 tools/add-lab-normals-and-temps.py`
  (`--check`) writes a "Normal:" line for each lab it knows (ranges from her own pages: Na 135–145, K 3.5–5.0, glucose 70–110,
  BUN 10–20, creatinine 0.6–1.2 ...), with pregnancy, newborn and child ranges or none where an adult range would mislead,
  never for vital signs and never on a question that asks what normal is; and adds "(100.4°F)" after every Celsius temperature
  in every quiz copy and feedback row. Changing question text would detach its pointer and wrong-choice explanations, so the tool
  adds the new text to `question-links.json` as another key for the same id. Run it after adding questions.
- **Every bedside test or assessment gets a card on `bedside-tests.html`** (Caroline, 2 Dec: "make it a rule that if a bedside
  test is not on the bedside tests page, it gets added to it"). When a question, guide or new page mentions a test, sign or
  bedside assessment (a maneuver, a scale, a screening test such as the 1-hour and 3-hour glucose tests) that has no
  `article.tst` there, add one in the same format (what it tests, how to do it, what a positive looks like, the bit that
  catches people, a link to the full page), give it an `id`, and run `refresh-site-counts.py` and `build-search-index.py`.
- **No duplicate or near-duplicate questions in a bank** (Caroline, 4 Dec). `python3 tools/dedupe-questions.py --report [--min 0.70]` lists pairs; removals go in `tools/dedupe-decisions.json` (Mega Quiz by `qid`, two copies can share a stem) and `--apply`. Keep the copy that is in its course quiz, else the one with `src` and the fuller rationale. Same question under two courses, or on two NUR 258 module pages, stays. On 4 Dec 17 Mega Quiz copies and one NUR 235 copy went. When a key or teaching is in doubt and her textbooks are silent, look it up on the web, scholarly sources only (4 Dec: the IBS low-FODMAP key, tourniquet placement).
- **The right answer must not always be "A"** (2 Dec). Helpers writing questions from transcripts put the key first about
  two times in three, and the quizzes show choices in stored order. `python3 tools/shuffle-choices.py MERGED.json...` reorders
  each new question's choices (seeded by its qid) in every copy and in its feedback row; run it after every merge.
- **Every wrong answer choice says why it is wrong** (Caroline, 27 Nov: "doesn't explain why the incorrect choices are
  incorrect"). The "Incorrect answers" panel (`assets/quiz-study/links.js`) shows `options[i]` from
  `assets/quiz-study/feedback-*.json` under each wrong choice; an empty slot now shows nothing (the old stock line, "The course
  explains these choices together in the clinical rationale above", was often untrue and is gone). On 27 Nov helpers wrote all
  4,212 missing NUR 234/235/258 explanations; `python3 tools/choice-explain-batches.py --report` counts what is still empty
  (NUR 198, 175, 125 and unmatched questions, about 7,800 slots), `tools/choice-explain-batches.py OUTDIR --courses=...` batches
  them and `tools/apply-choice-explanations.py OUT.json...` merges written texts (never overwrites one). A new question needs
  one or two plain sentences per wrong choice. 3 Dec ("Incorrect answers need explained"): about 500 single-answer and select-all
  questions had no feedback row, so no panel at all; `python3 tools/add-feedback-rows.py` adds a row for any that lack one
  (`--check` to verify). After adding questions run it, then `choice-explain-batches.py --report`, and have every empty slot written. Two keys were wrong and fixed that day: the AKI plan-of-care select-all
  (I&O and daily weights is correct) and "4 cm dilated" (latent phase: her slides start active at about 6 cm).
- **A question that gives a lab value shows its normal range** (Caroline, 21 Oct: "I would like the
  normal values in", then the same day: "I don't need or want the normal vital sign values, just the normal lab
  values"), even where spotting the abnormal value is the point. Blood pressure, pulse, respirations,
  temperature, fetal heart rate, contractions, reflexes and urine output get no line; their entries stay in
  the list with `None` so the tool keeps them out. `python3 tools/add-normal-values.py`
  writes a yellow `span.normals` line into every copy (NUR 234 quiz, module page, Mega Quiz) from its list,
  and rewrites lines it wrote before if the list changes (`--check` to verify). Add an entry when a new
  question gives a lab value; key it on words before the value, not across the sentence it splits.
  A value in the answer choices counts too: those entries live in its `CHOICES` list and the line goes
  after the question, above the choices. Questions that ask what the normal range *is* are left out.
  The Mega Quiz's `rich()` lets a span through only as a bare `<span class="x">` (a `style` attribute printed
  the whole tag as text on 21 Oct), so the tool writes bare spans there and `super-mega-quiz.html` styles `.normals`.
- **`course-materials/` is Codex's NUR 235 Modules 7-13 collection** (11 Oct): completed concept maps
  and case studies with answers, one page per original slide, own `study.css`/`study.js` (never load
  those site-wide). The module pages reach it through 14 gallery cards in `infographics.html`
  (`img/previews/cm-*.webp`), so `wire-module-visuals.py` writes them like any other card. The PPTX
  `original-media/` folders were left out (nothing links them), so were the two byte-identical "(1)"
  originals; the Neuro and Fracture PPTX were too big for the connector and link to copies in the
  link-shared Drive folder "NUR 235 course materials - originals for the site". Its "Check with your
  instructor" asides sit beside six questionable keys; keep them there, never copy those keys into a quiz.
  Its other keyed questions (69, from Modules 7, 8, 10, 11, 12) are in the module quizzes, nur235-quiz.html and
  super-mega-quiz.html, each with a `src` naming the deck and slide; grids, drop-downs and calculations were
  rewritten as single or select-all. Endocrine slide 6 was left out too: its priority key is not textbook.
  A gallery card can name its own inline preview with `data-vprev` (a Drive URL or an image path); the
  case-study cards use it to show Caroline's PowerPoints in Drive, because framing the answers page showed
  only its header bars.
- **Every infographic card shows the picture itself** (Caroline, 11 Oct: no more "Open matching
  infographics"). `python3 tools/add-igcard-previews.py` gives each hand-written `a.igcard` a preview,
  matched to the gallery by Drive id, linked page or title; search-link cards are pointed straight at
  their infographic. It skips the generated Visual-references blocks: `wire-module-visuals.py` borrows
  the same finder for cards with no `img/previews/` thumbnail. Run it (then `--check`) after adding
  hand cards. Cards now carry `hasprev`, so any tool matching `class="igcard pdfh"` must allow
  `(?: hasprev)?` — `wire-sn-previews.py` once stripped 325 "Preview here" buttons over exactly that.
- **`visual-mnemonics/` is Codex's 18-picture memory workshop** (11 Oct), six per course, each inserted
  as `figure#vm-<slug>` beside its topic with `visual-mnemonics/vm-insert.css`, plus 18 gallery cards
  and a hub link. Its SIADH/DI picture says DI "can" raise sodium; the page caption and viewer box
  restate her rule (HIGH). Never insert a second copy of a figure: check the id first.
- **`pediatric-visuals/` is Codex's 74 disease cards for NUR 235 Modules 7–13** (11 Oct): one viewer per
  disease, WEBP plates, `div.pv-block#pediatric-visuals-mN` inside each module's Infographics slot plus
  "Picture + mnemonic" rows beside her own topic boxes, scoped `pv-insert.css`, 74 gallery cards marked
  `data-pv`. Intussusception and GERD viewers carry a "What your course page says" note; keep them.
  The study pages carry them too (12 Oct): `python3 tools/wire-pv-study-links.py` writes a picture row
  (`<!-- pv-study -->`, inline styles) beside each disease on 34 NG pages from `tools/pv-study-map.json`
  (`--check`, `--remove`, `--list`); adult pages get "In children:". Edit the map, never the rows.
- **Side menus fold.** Codex's `.study-rail` (the 9 jewel pages) gets a toggle from
  `assets/jewel/rail.js`, closed on phones and open on a computer; link it on any new jewel page.
  The site drawer closes on Escape or a tap outside it. The Mega Quiz filter drawer opens on
  arrival on purpose; she asked for that.
- **Quiz filter buttons are never greyed or disabled** (Caroline, 1 Dec: "These are automatically greyed out again", after the
  25 Nov fix kept the grey). On the Mega Quiz, the three course quizzes and `pharmacology-new.html` a chip with nothing under her
  other filters only carries `data-none="1"`, which looks like any chip; tapping it switches to it, sets the clashing rows back
  to All and says "✅ Cleared … so … has questions." Her last quiz's filters still come back on arrival. A chip with no
  questions at all is removed, not greyed (the pharmacology page's NUR 234 Labor & Birth chip held only case-style items).
- **When sources disagree, go with her textbooks** (Caroline, 7 Oct: "Go with what my textbooks
  say"). For NUR 234 that is Pillitteri, *Maternal and Child Health Nursing*, and the ATI Maternal
  Newborn book. So: boggy uterus deviated to the right = **empty the bladder first**, then massage;
  boggy and midline = massage first; PPH and cord prolapse include oxygen by mask. Where ATI itself
  hedges (late decelerations: oxygen "if maternal hypoxia or per policy"), the site follows ATI's
  decelerations section. A newer guideline can be mentioned as a side note, never as the answer key.

## Her other repos

`drug-guide`, `NUR-125-Fundamentals`, `Laboratory-and-Diagnostic-Tests-for-Nursing`,
`NUR-175-Study-Guide`, `NUR-198-Study-Guide` — all public Pages sites, linked from
this one with `../`.
