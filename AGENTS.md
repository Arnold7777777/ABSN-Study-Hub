# Notes for Codex (and any other agent) working on the ABSN Study Hub

**Quiz questions and answers: read `QUIZ-RULES.md` first** (Caroline, 4 Dec: one rule sheet for Claude and Codex; a copy is in her Google Drive as "Study Hub quiz rules - questions and answers", doc id 1WzsctcCRZgp_zQPzKp1VDIwXWX8jqkKJqeTZM-f-S0o). Every wrong choice explained, every question pointing at the exact teaching block, keys follow her textbooks, disputed keys go to her.

Caroline's study site for her ABSN program. Static HTML on GitHub Pages, served from `main`.
Claude keeps the full working notes in `CLAUDE.md`. This file is the short list of rules both
of us follow. Caroline asked for it on 31 Oct 2026, after a large edit dropped parts of the site
without anyone noticing.

## Who reads this site

Caroline is 50, has ADHD and a vision impairment, and reads on a phone with everything magnified.

- Test every page you change at **320px and 390px wide**, not just desktop.
- **Nothing may scroll sideways.** Put wide tables and diagrams in their own `overflow-x:auto` box.
  Let long words and slash-joined phrases wrap (`overflow-wrap:anywhere`).
- Tap targets **at least 44px**, text **at least 12px** (most body text is 16px).
- Contrast meets **WCAG AA**. Composite any translucent background before you measure it.
- Exam reviews use indented bullets for facts under a heading, numbered lists for actual sequences,
  and lettered lists for answer choices. Preserve the source's nesting and choice labels.
  Use `assets/study-reviews/guide-outline.css` and the list helpers in `tools/study_outline.py`.
- Reserve every image's box before it loads (`width`/`height` or `aspect-ratio`), so the page doesn't jump.
- The site is **dark and jewel-toned**. A light "paper" page needs `assets/jewel/jewel.css` linked last
  and `<body class="absn-jewel">`.

## Study Hub readability

**Standing formatting rule (Caroline, 18 Dec):** Make good use of visible indentation and bullets in all study material, including course guides, topic pages, rationales, drug cards, review sheets and generated handouts. Give each concept a short heading, separate facts into concise bullets, nest related details one level under their parent point, and reserve numbered lists for genuine sequences. At magnified phone widths, preserve indentation without forcing horizontal scrolling.

Use the shared navigation on every study page and quiz across the Study Hub sites. Keep **Home** labeled and styled consistently and route it to the ABSN Study Hub. Provide **Site home** for the companion course or reference landing page when it has a separate destination. Provide **Mega Quiz** access and keep its question-count controls available. Changing a count or filter must preserve the selected quiz order.

Use a dark, jewel-toned, Klimt-inspired medical background across all Study Hub sites. Preserve existing site art that fits this style and use the shared medical mosaic as the default. Keep content panels opaque enough for readable contrast and honor Calm view.

Apply this to every Study Hub page, quiz, guide, storybook, and generated study resource.

- In every course and exam review, start topic cards collapsed. Opening a topic shows its teaching, pictures and matched handouts together. Give the pictures a separate toggle that starts open inside the topic. Retain their source and full-size links. Omit review-tracking checkboxes, buttons and progress counts. Keep quiz answer and navigation controls.
- In every class, write the full clinical term followed by the abbreviation in parentheses at first use on each card. Start fresh on the next card. Apply the same rule to exam questions under `QUIZ-RULES.md`.
- Start with the finding, decision, or action the reader needs. Use the fewest words that preserve the clinical point and its rationale.
- Give related ideas their own short heading and space between blocks. Use bullets for parallel facts, numbers for sequences, and lettered answer choices where the quiz calls for them.
- Indent supporting points under their parent. Line up wrapped text with the item text and keep nesting shallow at phone widths.
- Use a clear type hierarchy and selective bold for clinical cues, first actions, and key distinctions. Keep body text consistent and readable.
- On every nursing class and module guide, use **See this → Think this** for high-yield assessment cues. Name the observable finding, the likely pattern or concern, and the first nursing action when it matters. Keep each cue to one short bullet. Present a cue as a reason to assess or act, with the level of certainty the evidence supports.
- Check at 320 and 390 pixels. Keep examples, references, and longer explanations easy to open from the summary.

## Her content rules (the answer key)

- **Her textbooks are the answer key.** For NUR 234 that's Pillitteri and the ATI Maternal Newborn book;
  for med-surg, the ATI Med-Surg book. A newer guideline may appear as a clearly labelled
  **side note**, never as the answer.
  - Boggy uterus deviated to the right: **empty the bladder first**, then massage.
    Boggy and midline: massage first.
  - PPH and cord prolapse include **oxygen by mask**.
  - Diabetes insipidus sodium is **HIGH (hypernatremia)**. "May be normal" is a side note only.
  - Clear drainage after head trauma or pituitary surgery: **check for glucose and a halo ring**.
    Beta-2 transferrin is a side note.
- **No "APE To Man."** The heart-point mnemonic is **"All People Enjoy Time Magazine"**. The only
  exception is a Simple Nursing handout that prints it.
- A question that gives a **lab** value shows its normal range. Vital signs, fetal heart rate,
  contractions, reflexes and urine output get no normal-range line.

## Never publish these

- **A Zoom share URL, or any pointer to the "NUR Zoom Backups" workbook.** The URL itself is the
  access credential.
- Links to her "My PC / Downloads" copies. Link the copy in a shared Drive folder, or classmates see "You need access".
- `cdn.fbsbx.com` links. They expire.
- Absolute `https://arnold7777777.github.io/...` links between her pages. Use relative links.

## Don't break what the tools write

Many blocks on these pages are written by scripts in `tools/`. They are matched by exact text.

- **Don't re-serialise or reformat pages.** Don't run whole files through an HTML parser and save
  the result. That reorders and lower-cases attributes, turns `data-x` into `data-x=""`, adds `/>`,
  and stops the tools recognising their own blocks. Edit the parts you mean to change.
- **Never delete or hand-edit these generated blocks.** Change the tool's data and re-run it instead.

  | Block | Written by |
  |---|---|
  | `nav.absn-back` bars at the top and bottom of every page | `tools/wire-back-links.py` |
  | Reader layer on Modules 1–7 (`data-sr-added`, `data-sr-inline`, `#sr-config`) | `tools/wire-module-reader.py` |
  | "Play this module" arcade cards | `tools/wire-arcade-cards.py` |
  | Simple Nursing "Preview here" panels | `tools/wire-sn-previews.py` |
  | Visual-references slots and `details.modvis[data-vismod]` panels | `tools/wire-module-visuals.py` |
  | `a.ngx` links on every "NG-###" mention | `tools/wire-ng-xrefs.py` |
  | Yellow `span.normals` lab-range lines | `tools/add-normal-values.py` |
  | `spotify-*.html` pages | `tools/build-spotify-library.py` |
  | `lecture-library.html` | `tools/build-lecture-library.py` |
  | `nur234-flashcards.html` | `tools/build-nur234-flashcards.py` |
  | Counts on the homepage, nav and module slots | `refresh-site-counts.py`, `refresh-nav-counts.py`, `refresh-module-info-counts.py` |
  | The back-to-top arrow (`absn-top.js` tag) on pages that don't load `absn-hidebar.js` | `tools/wire-top-arrow.py` |
  | `study-reviews/*-simple.html` exam guides | `tools/build-simple-exams.py` |
  | `transcripts/*.html` lecture transcripts | `tools/build-lecture-transcripts.py` |

- **Quiz pointers go to her guides, not to quiz-made pages** (Caroline, 24 Nov: "a pointer to a location in
  the guides that teaches about the exact item on the questions, preferably an already-established infographic,
  not the ones created for the quiz. The infographic needs to be very closely related"). `assets/quiz-study/links.js`
  no longer adds "Open illustrated review" or links `study-reviews/quiz-topics/`. It shows one link from
  `assets/quiz-study/guide-pointers.json`: "Where this is taught" before she answers, and the named picture or
  guide section after (the name can give the answer away). That file is written by
  `python3 tools/build-quiz-pointers.py --compile` from `tools/quiz-pointers.json`; `--check` verifies it. Please
  don't put the old button back, don't point a question at a page or graphic made for the quiz, and don't
  regenerate `question-links.json` with new ids without re-running the tool (pointers are keyed by those ids).
  To change one pointer, edit its entry in `tools/quiz-pointers.json` and re-compile. A loose match is worse
  than none: when nothing established is truly about the item, leave it `null`.
- **Pointers land on the exact block** (Caroline, 3 Dec). Guide pages carry stable ids from
  `tools/wire-section-anchors.py` (run it after adding a guide page; never rename an existing id - quiz pointers use
  them). `tools/quiz-pointer-precise.json` maps each question to `page#id`; edit it or use
  `tools/refine-quiz-pointers.py`, then `build-quiz-pointers.py --compile`. A question no guide teaches gets no pointer.
- **Storybook and Deep Dive links** reuse the quiz's existing guide target and reveal the title after checking an answer.
  A story chapter's “Read the full explanation” link connects it automatically when it points to the same anchor.
  Deep Dive pages are recognized from the homepage tiles and their catalogs. Add other exact matches once by
  section in `tools/quiz-reading-paths.json`. Run `python tools/quiz_reading_paths.py --write` to refresh these links
  alone. The regular quiz-pointer compile also refreshes them.
- **Every page gets the up arrow** (Caroline, 11 Nov: "make all the stuff have up arrows"). The purple
  back-to-top button at the lower right comes from `absn-hidebar.js`, or from `absn-top.js` on a page that
  doesn't load hidebar. About 230 pages from your recent folders had neither: `study-reviews/`,
  `transcripts/`, `pediatric-visuals/`, `visual-mnemonics/`, `course-materials/`, the
  `assets/modules-1-7/visuals/` companion pages, `more/`, the new `neuro/` pages, `thalassemia/`, the arcades.
  An in-page "Back to top" link at the bottom is not a substitute. When you add a page, either load
  `absn-top.js` yourself (path relative to the page, e.g. `<script defer src="../absn-top.js"></script>`
  before `</body>`) or run `python3 tools/wire-top-arrow.py`. If a generator writes the page, put the tag in
  the generator's template, as `build-simple-exams.py`, `build-lecture-transcripts.py`,
  `build-nur234-flashcards.py` and `build-spotify-library.py` now do, or the next rebuild strips it.
- **Re-run `wire-back-links.py` after `build-simple-exams.py` or `build-lecture-transcripts.py`.** Those two
  rewrite their pages from scratch and drop the Study Hub / parent-guide bars (18 pages lost them on 11 Nov
  until it was re-run).

- **After you edit pages, run the checks and fix anything they report:**
  ```bash
  for t in wire-back-links wire-module-reader wire-arcade-cards wire-sn-previews wire-module-visuals \
           wire-ng-xrefs add-normal-values refresh-site-counts refresh-nav-counts refresh-module-info-counts \
           build-spotify-library wire-top-arrow build-quiz-pointers; do python3 tools/$t.py --check; done
  python3 tools/check-duplicate-ids.py
  python3 tools/build-search-index.py      # nothing is searchable until it is in search-index.json
  ```
- Search results show a picture (Caroline, 24 Nov): `tools/resource_search.py` stores each infographic's gallery
  preview and each lecture's Drive thumbnail in `resource-search.json`; `index.html` draws it in a fixed-height box.
- **Click-a-column grid questions** (Caroline, 24 Nov: "can you make it a click a column"). `nur258-quiz.html` and
  `super-mega-quiz.html` carry a `matrix` NGN type beside matching/bowtie: `{"type":"matrix","stem":"<p>…</p>",
  "cols":["Associated","Not associated"],"rows":[{"text":…,"answer":0}],"why":…}`, a real radio table, one 44px cell
  per column, graded per row, with her pick and the right column marked after Check. A "Click a column" Style button
  filters them. `nur258-qbank.js` (the module-page quizzes) has no NGN renderer, so it keeps a select-all copy.
  `build-quiz-pointers.py` reads a matrix item's `stem` as its question text.
- Fix a game item by its `id` and keep the id, or her saved progress detaches.

## Current semester navigation and public exam dates

- NUR 234, 235 and 258 landing pages start with exam number, then numeric module order.
  File topic features inside their module; brachytherapy belongs in NUR 258 Exam 4, Module 10.
  Keep course-wide tools and the full slide catalogue after the exam sections.
- `tools/organize-semester-pages.py` owns the `#course-study-resources.semester-overview` blocks.
  It preserves the existing resource HTML and anchors. Re-run it after changing module labels or dates.
- The public exam calendar uses the reviewed snapshot `assets/calendar/fall-2026.json`.
  Caroline authorized publishing course exam dates only. Never store raw private calendar exports,
  calendar IDs, personal events, credentials, or private feed URLs in this repository.
- Refresh from connected Google Calendar and its Canvas calendar, reconcile newer dated entries
  against old TBA placeholders, retain testing windows, and label due times as deadlines.
  Keep stable public event IDs and update `checkedOn`. This is a manual snapshot, not live private-calendar sync.
- After refreshing dates run `tools/build-exam-calendar.py`, `tools/organize-semester-pages.py`,
  `tools/wire-back-links.py`, and `tools/build-search-index.py`. Verify public ICS date ranges use
  an exclusive end date. Absolute site URLs are needed inside the downloadable calendar and Google
  Calendar event descriptions; ordinary links between website pages remain relative.

## Concise exam guides (NUR 234, 235, 258)

- Cover every Content Review / Key Concept Review item, not a sample of flashcards.
  `tools/concise-topics-234.json`, `-235.json`, and `-258.json` hold the sourced
  topic cards; grouped cards list every original item in `covers`.
- Keep each card brief: **Recognize / Act / Remember**, usually 35–65 words total.
  Keep safety qualifiers and key exam distinctions even when extra words are needed.
- Use official module numbers. NUR 234 Module 11 includes postpartum family and
  newborn nutrition; Module 12 is postpartum complications; Module 13 is normal
  and high-risk newborn care. Legacy module page numbers differ.
- `tools/concise_guides.py` and `assets/study-reviews/concise.css` / `concise.js`
  provide search, the full checklist, optional single-topic viewing, and browser-only
  progress. Keep stable topic IDs so exam and final checks stay connected.
- Keep matching original handouts and original memory visuals with their topic,
  behind an inline Pictures + handout disclosure. Clearly identify missing matches.
  Preserve the existing guide and practice material below the concise cards.
- Run `build-simple-exams.py`, `wire-back-links.py`, `check-concise-guides.py`,
  and the standard checks after edits. NUR 258 Exam 4's original conversion must
  remain intact; the builder updates only its marked concise block.
- Module 11 reproductive illustrations are placed by `wire-module11-inline-visuals.py`
  from `module11-inline-placements.json`. Keep its marked figures beside their
  subject; do not shrink them into thumbnails or add another preview disclosure.
  Preserve original galleries and source/attribution links. Run its `--check` too.

## Lectures and podcasts

- `lectures.html` is the complete list of her recordings. `lecture-library.html` mirrors her
  "NUR Lecture Library" workbook and nothing else.
- **Workbook table rows are uniform: every data row the height of three wrapped lines** (Caroline, 2 Dec: "It's a table
  and should be square. Wrap text"). `python3 tools/fit-workbook.py IN OUT` does it; never set per-row heights by hand.
- **The live "NUR Lecture Library" Google Sheet is `1Jdn7vVCfwo3RzqCf03DAAXD4ylba8SC1-_rvl4zUR5M`** since 2 Dec. `lecture-library-sheet.html`
  always redirects to the current one; the site links that page, never a Sheet id. The old Sheet
  (`1baCPjAJu0ZQlZdnApl1AdxmHoKJaaS2qr8lRAyZmScA`) is retired: do not edit it or add rows to it.
- **Keep the published spreadsheet link.** For future updates, prepare a complete updated workbook as a separate file
  in Google Drive. Export the current workbook to .xlsx and make the updates on the copy. Run
  `tools/label-file-or-link.py` and then `tools/fit-workbook.py`. Open the live workbook linked by
  `lecture-library-sheet.html` and use File → Import → Replace spreadsheet with the verified workbook. Check that
  the original link still opens the updated tabs and that the existing sharing remains in effect. Rebuild
  `lecture-library.html` from the verified workbook.
- **The workbook must look finished on a phone in dark mode** (Caroline, 2 Dec, a screenshot of black empty cells: "Doesn't
  look good ... and any other ones that look like that"). Every table row is filled edge to edge (A to the last headed
  column), each tab's banding rule covers its whole table, every border is white, text on a fill is white, and there are
  no unfilled cells inside a table. Rows added below a table must copy that table's fills; `fit-workbook.py` now fills
  gaps, stretches banding and whitens borders, so always run it last. New tabs get the same treatment (dark jewel fills,
  white text, white grid), never raw black-on-nothing rows.
- **Links inside the workbook are internal** (`'Tab'!A12` hyperlinks with `display` set), never a full
  `docs.google.com/spreadsheets/d/<id>#gid=` URL: those break every time the Sheet is replaced.
- The **Learn Nursing 101** podcast episodes live only on `spotify-nur125/198/234/235/258/pharmacology.html`.
  She asked that they never share a page with her own recordings.
  Each episode also carries a same-topic YouTube video and a no-Spotify MP3 link (`tools/spotify-episodes.json`);
  the workbook gets them as "<class> YouTube" tabs. Edit the JSON and run `tools/build-spotify-library.py`.
- A new lecture is named `COURSE_TermYear_Lecturer_Wk##_Day#_Description.mp4`, where the `Wk` number is the
  module number. Use `WkNA`/`DayNA` when a field is unknown, and never guess a lecturer.
  Uploads named `NUR234_Chapter_<n>_(Source).mp4` are Buhler's chapter series (her workbook files them under
  Buhler); label them "Buhler (likely)" until a transcript names the speaker. Since 25 Nov the Drive connector
  cannot rename files it did not create: copy into the course folder under the convention name instead, and
  give Caroline the names to paste in.
- When you hand her a new spreadsheet, give its direct Drive link (`https://drive.google.com/file/d/<id>/view`),
  never just its name. She asked for this as a rule on 24 Nov.
- Every lecture tab shows Exam and Module (Caroline, 25 Nov). Recording tabs start with Exam, then Module (the NUR 258
  tabs read "Module N", not "Week N"); the Exam Reviews tabs have Module second. Fill both on any row you add.
- Every workbook row needs a clear topic in Notes (Caroline, 25 Nov). A second row for the same recording copies the
  real file name and topic and says "(same recording as row N)".
- Simmons recorded no NUR 258 Week 11 or 12 lecture; her students were sent Halecka's. Don't look for them.
- An unnamed NUR 258 weekly lecture: count "okay so" and "so again" in its transcript. Halecka says each ~20-40 times per
  10,000 words, Simmons about once (26 Nov). File it under the matching lecturer's tab.
- **Workbook tab order** (Caroline, 26 Nov: "in order by course, then by instructor, then exam reviews, then review videos").
  START HERE, Study by Exam, Sort me; then NUR 234, 235, 258, 198, 175, 125 and Pharm, each as its instructor tabs, then
  "<course> Exam Reviews", then ONE "<course> Review videos" tab; Exam Reviews (other classes) last. NUR 198/175 lectures with
  no named instructor go on "<course> Lectures (not named)". Simple Nursing, Osmosis, Klimek, podcasts, Spotify episodes,
  YouTube videos and playlists all share the Review videos tab ("You don't need to separate the review videos"); the
  Lecturer column says the source, and Spotify/YouTube rows are tagged "(Spotify)", "(YouTube)", "(YouTube playlist)" ...
  `build-spotify-library.py --xlsx` and `build-online-tabs.py --xlsx` still write separate tabs: run
  `python3 tools/fold-review-tabs.py IN OUT` after them to fold those into Review videos (it adds an "Other link"
  column for the no-Spotify MP3 and skips links already there). `build-lecture-library.py` leaves the tagged rows off
  `lecture-library.html`. Row 3 of every course tab is a nav row listing that course's own tabs (internal links, display set).
- **Each course keeps its colours** (Caroline, 26 Nov: "what happened to the color coding", after a rebuild copied NUR 234's navy
  onto every START HERE block and nav button). START HERE: each course heading and its rows in that course's colours, rows
  alternating (NUR 234 0B1B36 / 24406B / 1B3057, NUR 235 06302B / 16645A / 0F4C44, NUR 258 2E0F2B / 612A5A / 4A1F45, NUR 198
  083028 / 155E54 / 0C5439, NUR 175 purple 24183F / 4A3A85 / 3B2A6E, NUR 125 123C47 / 276B7D, Pharm 3D0F1E / 7A2140). Row 3 of
  each tab: the tab you are on is in the course colour, the others light grey (EDEDED). Sheet tabs carry the course colour.
  When a script writes these cells, copy styles per course, never one cell's style for all (`wb/build22b.py`).
- **No Zoom backups in the workbook** (Caroline, 26 Nov: "get rid of the zoom backup rows and tabs"). The Zoom nav buttons,
  START HERE's Zoom Backup lines and rows that only pointed at the Zoom-backups sheet are gone. Recordings that were merely
  captured on Zoom stay.
- Her short screen-recorded review videos are Osmosis: Lecturer "Osmosis from Elsevier", file names `..._Osmosis_...`.
- One row per recording per course in the workbook (same Drive id or byte size = same recording); exam preps live on the Exam
  Reviews tab only; a two-module recording is one row "Modules N–M" and one card on lectures.html under the first module. The same
  video under two courses stays in both (Caroline, 26 Nov). No empty coloured rows; banding covers every column.
- File Learning Success Center recordings under the course’s Exam Reviews tab and enter `LSC` as the lecturer.
  For other recordings, use a named instructor’s tab when the recording identifies the instructor. File recordings
  whose instructor remains unidentified under the course’s Review videos tab.
- Run `python3 tools/fit-workbook.py IN OUT` last on every workbook build: it sizes columns and rows to their text
  (Caroline, 26 Nov). No half-empty rows: a row with only a note, or only Exam and Module, is a leftover to delete.
- Run `python3 tools/label-file-or-link.py IN OUT` before fit-workbook on every workbook build: links read "📁 Recorded file" / "📁 Recorded audio" (her Drive copies) or "🔗 YouTube link", "🔗 Spotify link" etc. (Caroline, 1 Dec). fit-workbook also gives every table cell a thin white border.
- When she has to run something in Command Prompt, paste the full line as text in your reply. Don't make her open a file to copy it.
- The workbook's "<class> Online" tabs (YouTube and Spotify playlists, textbook chapters first) come from
  `tools/online-playlists.json` via `tools/build-online-tabs.py`; they never reach `lecture-library.html`.
  Their first two columns are Exam and Module, from each entry's `exam`/`module` in that JSON.

## Images

- Default original Study Hub visuals to dark jewel tones and subtle Klimt-inspired abstract gold mosaic accents. Keep patterns in borders or corners and use solid, high-contrast backgrounds behind clinical text and diagrams.
- For nursing topic reviews, embed the matching original Simple Nursing handout inline beside the relevant explanation. Include an original picmonic-style memory visual inline with the topic. Label each source, retain existing visuals, show the whole image at its natural proportions, and provide a working full-size link. Use a matching handout when available and identify any missing match accurately.
- Gallery previews: `img/previews/`, **longest edge 760px, WEBP quality 82**. The card's `<img>` points
  at the preview and its link at the full image.
- Study pages keep the full-size image.

## Committing

- Stage explicit paths. Never `git add -A`, so half-finished edits don't get published.
- Claude also commits to `main` on this repo. Pull before you push.

- **A recording carded under two modules counts once** (24 Nov). An exam prep that covers M11 and M12 is carded
  in both module blocks on `lectures.html`; `refresh-nav-counts.py` counts distinct `<a class="rec">` links for the
  course and site totals, and `build-lsc-coverage.py` counts distinct Drive ids for its session totals. A module's own
  "N recordings" heading still counts every card in it. Counting cards had put NUR 258 four over.
- **Questions written from lecture transcripts** carry a `src` naming the recording ("NUR 258 Exam 5 review session
  recording (24 Nov)", "NUR 258 Week 12 lecture (Halecka, 19 Nov): ..."). Read the `.srt` from Drive, key the textbook
  where the speaker disagrees (Halecka called trichomoniasis fungal and heat-stroke sodium low; neither went in), and
  add each question to all of its copies: the course quiz, the module bank (`nur258-qbank.js` or the NUR 235 module
  page's `#qbank`) and the Mega Quiz, then `build-quiz-pointers.py --compile`.
- Quiz question text is plain text plus b/i/br/`span class` - never wrap it in `<p>`. Run `python3 tools/check-quiz-markup.py --check` after adding questions.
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
- Playlist pages (`*-instructor-lsc-exam-playlists.html`) are generated by `tools/build-exam-video-playlists.py` from `tools/exam-video-playlists.json`: every list has "📱 Open in VLC (Android)" and "(iPhone)" buttons, and NUR 234 has a Learn Nursing 101 Spotify fold per exam plus a podcast `.m3u` (Caroline, 1 Dec). Edit the JSON, never the pages. For VLC audio corrections, keep the original Drive ID, verified replacement ID, runtime and timing map in `tools/vlc-recording-edits.json`. Run `python3 tools/vlc_recording_edits.py` after exporting other VLC lists, then run it with `--check`. Playlist bookmarks follow the corrected recording clock. The Windows launcher speech profile is in `tools/StudyHubVlc.cs`.
- **Playlist audio style guide.** Every playlist plays at **1×**. When the source was captured at the wrong speed, restore the original speaking pace with pitch-preserving processing in the replacement file and leave the player at 1×.
  - Make speech consistent between recordings. Aim for about **−18 LUFS integrated** and keep true peaks at or below **−1.5 dBTP**. Use gentle EQ and only as much noise reduction or limiting as needed. Listen for clipping, pumping, muffled consonants, and distortion. Use a cleaner source when one is available.
  - Trim long silent stretches and dead air at the start and end. Keep natural pauses, quiet speakers, questions, and clinical sound examples. Spot-check the beginning, end, and both sides of each cut. Check audio/video sync and remap chapter times to the cleaned recording.
  - Publish a cleaned copy only after checking speech clarity, loudness, speed, cuts, and timestamps. Keep the original source and use its existing permissions. If a recording is still the original, identify it as such instead of labeling it cleaned.
- In the workbook, put **Link immediately after Resource topic** and **Runtime immediately after Link** on the Playlists tab. Display VLC play time at 1× in the Lecture Library and workbook. Sum the playable excerpts from playlist metadata and verified recording lengths in `tools/playlist-track-runtimes.json`. Label partial totals with the number of untimed tracks and keep browser-only lessons out of the VLC runtime.
- High-yield Osmosis playlists use `tools/osmosis-nclex-playlists.json` for course, exam, and track selection. Use exact source track titles and check excerpt timestamps against captions. Regenerate with `python3 tools/build-osmosis-nclex-playlists.py` and `python3 tools/build-exam-video-playlists.py --provider-index-only`.
- Quiz filter buttons are never greyed, struck through or disabled (Caroline, 1 Dec: "These are automatically greyed out again"). A chip with nothing under the other filters carries only `data-none`; tapping it clears the clashing filters and says so. A chip with no questions at all is removed.
- **Spread the right answers across A-D.** Quizzes show choices in stored order; never put the key first by habit. `tools/shuffle-choices.py` fixes a batch after it is merged.
- **Every bedside test or assessment gets a card on `bedside-tests.html`** (Caroline, 2 Dec: "make it a rule that if a bedside
  test is not on the bedside tests page, it gets added to it"). When a question, guide or new page mentions a test, sign or
  bedside assessment (a maneuver, a scale, a screening test such as the 1-hour and 3-hour glucose tests) that has no
  `article.tst` there, add one in the same format (what it tests, how to do it, what a positive looks like, the bit that
  catches people, a link to the full page), give it an `id`, and run `refresh-site-counts.py` and `build-search-index.py`.

- **Quiz lab values show their normal range and every °C its °F** (Caroline, 3 Dec). Run
  `python3 tools/add-lab-normals-and-temps.py` after adding questions; it keeps each question's id by adding its new text
  to `assets/quiz-study/question-links.json`.
- **No empty cards** (Caroline, 3 Dec: "delete empty cards and make sure they don't point to anything"). A card that
  renders as a title with nothing under it is deleted, not left as a placeholder; 14 NG-page picture cards whose diagram
  never arrived went that day. Before deleting one, check `tools/quiz-pointer-precise.json`, `tools/quiz-pointers.json` and
  `guide-pointers.json` for its id and repoint (or `none`) any question aimed at it. A module-page `vcard` holding only an
  `<h5>` is a label for the steps right under it (the four stages, cord prolapse, shock stages, decontamination): keep it.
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
- **A memory tip keeps its own drawing** (Caroline, 3 Dec: "put the picture with the memory tip"). Codex's 24 Oct graphics
  resend (a2382800) and the 23 Oct shock/neuro redesigns (eb2d2aa8) swapped 1,466 drawn diagrams for about one topic picture per
  page, leaving 325 cards with a heading and a 🧠/⚠️ tip and no drawing (NG-071's "four tracings" had no tracings). Asked, she chose
  "its own original": `python3 tools/restore-tip-drawings.py` puts back the exact SVG that sat above each tip, from before those
  commits, inside `<div data-tip-drawing>` (`--check`, `--list`; ids de-duplicated, "APE To Man"/"All Pigs" become "All People
  Enjoy Time Magazine"). The new topic pictures stay. A new picture never replaces a specific drawing again. absn-diagrams.js
  gives each wide drawing its own swipe box so the smallest label is 12px; a page that does not load it (NG-158 did not) shows
  2-4px labels, so load it on any page with an inline SVG.

- **No duplicate or near-duplicate questions in a bank** (Caroline, 4 Dec). `python3 tools/dedupe-questions.py --report [--min 0.70]` lists pairs; removals go in `tools/dedupe-decisions.json` (Mega Quiz by `qid`, two copies can share a stem) and `--apply`. Keep the copy that is in its course quiz, else the one with `src` and the fuller rationale. Same question under two courses, or on two NUR 258 module pages, stays. On 4 Dec 17 Mega Quiz copies and one NUR 235 copy went. When a key or teaching is in doubt and her textbooks are silent, look it up on the web, scholarly sources only (4 Dec: the IBS low-FODMAP key, tourniquet placement).

## High-yield course filters

- Keep the General, Pharmacology, and Nutrition cards in `tools/high-yield-guides.txt`. Regenerate and check the four main pages with `python3 tools/high_yield_guides.py` and `python3 tools/high_yield_guides.py --check`. Reuse the final guides’ topic pictures and handouts. Use ` ~ ` between distinct cue or action sub-bullets.

## Adult Med Surg hub

Regenerate the class, exam, and module outline with `python3 tools/build-adult-med-surg.py` after updating the NUR 198 course maps or NUR 258 exam sections. The combined quiz uses the existing Super Mega Quiz course filters.

## Matching question teaching

Add case explanations and direct teaching links in `assets/quiz-study/matching-lessons.json`. Use the canonical question ID and exact correct option text so both quiz versions use the same teaching when option order changes.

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

## Mark K lecture guides

- Edit the lecture notes and cue graphics together in `tools/mark-k-notes.txt`. Keep the original audio links in the NCLEX Prep recording list. Run `python3 tools/build-mark-k.py` and `python3 tools/build-mark-k.py --check`. The course shortcuts are generated by `tools/high_yield_guides.py`. Video excerpts and captions for the slides are in `tools/mark-k-excerpts.txt`. Render changed videos with `tools/render-mark-k-overviews.py` and the authorized local recording copies.
