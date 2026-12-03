# Task: write the missing teaching for quiz questions no study page covers

Repo: /home/user/ABSN-Study-Hub. This is the study site of Caroline, a 50-year-old ABSN nursing student (Joyce University). She has ADHD and low vision and reads the site on a phone. Under every quiz question, a "Where this is taught" link points at the exact block in her study guides that teaches it.

The questions in your batch have **no** such block. Your job is to write that teaching as new cards on the right guide page, so each question gets a link.

**DO NOT EDIT THE REPO.** You write a JSON file; I insert the cards.

## Input
Your batch file is a JSON list of rows, each with these fields:
- `id`: question id
- `course`
- `q`: the question
- `answer`: the keyed answer(s)
- `why`: the rationale
- `page`: the guide page it was filed under, relative to the repo root

## What to do
1. Read each question, its keyed answer and its rationale. Work out the **specific fact** a student needs in order to pick the right answer.
2. **Check first that no guide page already teaches it.**
   - grep the guide pages: the folders `cardio core endo essentials gi mh more musc neuro peds pharm renal resp skin pediatric-visuals visual-mnemonics`, plus `nur234-m*.html`, `nur235-m*.html` and `nur258-module-*.html`.
   - If a block with an `id` already teaches the exact fact, put `"<path>#<id>"` in `pointers` and write no card.
3. Otherwise **write a card**. Several questions on the same fact share one card.
   - **Where it goes:** on the row's `page` when it fits there, or on the guide page for that body system or drug when that page is the better home. The paths above are the guide pages.
   - **Module pages** (`nur23x-m*.html`, `nur258-module-*.html`) only when no NG page fits. On a module page, insert after a `div.mcard` that has an `id`.
   - `after`: the id of an existing **hand-written card** on that page (`div.card ...` on NG pages, `div.mcard`/`div.vcard` on module pages, `div.card`/section blocks on pediatric-visuals pages). The new card is inserted right after that element's closing tag. Choose the card on the same sub-topic.
   - **Never insert after or inside:** generated blocks, meaning anything with `data-slot`, `.vr-index`, `<!-- pv-study -->`, arcade / "Play this module" cards, `figure.sn-inline`, `nav`, quiz blocks or `#qbank`.
   - **Copy the markup of the card at `after`:** same tag, same class pattern (pick a fitting jewel colour class it already uses), same heading level and the same list classes. Look at the HTML around it (`grep -n 'id="AFTER"'`, then read nearby lines).
   - **Give the card an `id`:** a lowercase slug of its heading, unique on that page (grep to check).
4. **Card content.** House style: answer first, short, no wall of text.
   - A heading with one emoji landmark (🚨 emergency/never-do, ⭐ high-yield, 💊 drug, 🧪 lab, ⚠️ caution, ✅ do, ❌ don't).
   - Then 2–5 short lines or bullets.
   - Lead with the rule in `<b>…</b>`. Keep numbers and doses in the page's existing style; many use `<span class="mono">`.
   - No inline font sizes. Text must stay ≥12px, so use the page's classes. No fixed widths. Nothing that could scroll sideways.
   - End with a source line inside the card: `<p><small>Source: …</small></p>`.
   - **Add a drawn infographic when a picture teaches the fact better than words** (Caroline, 3 Dec: "You can make an
     infographic if needed. Just make any graphics as detailed as possible"): anatomy and landmarks, a sequence or
     priority order, a comparison (this vs that), a timeline, a lab or vital-sign scale, a waveform, a dosing schedule.
     Draw it as an inline `<svg>` right under the heading, in the style of the site's existing drawings (look at a
     restored one: `grep -n 'data-tip-drawing' cardio/NG-071_mi-myocardial-infarction.html`). Make it **as detailed as
     possible** - every label, value, arrow and step the teaching needs, not a decorative icon:
       - `viewBox` about 600-1000 wide, `role="img"` and an `aria-label` that says everything the picture says;
       - dark jewel-tone panels (`rgba(...)` fills with a bright stroke), light text (`#fff`, `#ffd76a`, `#bcd0ff`,
         `#7df0c6`, `#ff9db4`); every label at `font-size` 14 or more in viewBox units, weight 700-900 for labels;
       - no two labels overlapping, nothing outside the viewBox, ids inside the SVG prefixed with the card id;
       - no `<image>` or external files, no scripts, no `style="font-size…"` (use the SVG `font-size` attribute).
     The page's absn-diagrams.js gives a wide drawing its own swipe box so the smallest label stays readable on a phone.
     The facts in the drawing follow the same sources and rules as the text, and the card still states the rule in words.
5. **Sources, in this order:**
   1. **Her textbooks:**
      - ATI Adult Medical-Surgical Nursing. Partial text is at a text export of the ATI Adult Med-Surg eBook (Drive `1GtuTMq-UabTHQRgFaAxAtCNxqDlBlq0A` via read_file_content; Drive returns only Unit 1 to about the neuro chapters): Unit 1 through about the neuro chapters. grep it.
      - Brunner & Suddarth 14th; Pillitteri *Maternal & Child Health Nursing* (NUR 234/235); Videbeck (NUR 175 psych); Kozier (NUR 125). These are not readable here, so cite them only when you are sure the fact is standard there.
   2. **Scholarly sources found with WebSearch:**
      - NCBI Bookshelf / StatPearls
      - PubMed / PMC peer-reviewed articles
      - CDC, AAP, ACOG, AHA, WHO, NIH, FDA labels (DailyMed)
      - professional nursing bodies (NPIAP for pressure injuries, ANA, ...)
   - Caroline asked for scholarly sources: **never** cite Wikipedia, Healthline, WebMD, Nurseslabs, Quizlet or similar.
   - Name the source specifically: "StatPearls, *Acetaminophen Toxicity* (NCBI Bookshelf)", "CDC, *Measles: Post-exposure prophylaxis*". A URL is optional; put it in `sources`.
6. **Her rules. Never contradict these:**
   - Where sources disagree, her textbooks win.
   - DI sodium is HIGH (hypernatremia).
   - Boggy uterus deviated to the right: empty the bladder first, then massage. Boggy and midline: massage first.
   - PPH and cord prolapse include oxygen by mask.
   - Late decelerations follow ATI's decelerations section.
   - The heart-point mnemonic is "All People Enjoy Time Magazine", **never** "APE To Man".
   - Vital signs get no "normal" lines; lab values do.
7. **If the scholarly source disagrees with the keyed answer**, write NO card. Put the question in `disputes` with the source and what it says.
8. **If the question itself is broken** (blank answer, nonsense), put it in `skip` with the reason.

## Output
Write ONE JSON object to the output path you were given:
```json
{
 "cards": [
  {"page": "resp/NG-083_bipap-intubation.html", "after": "existing-card-id", "id": "new-card-id",
   "html": "<div id=\"new-card-id\" class=\"card sapphire\">\n  <h3>⭐ Weaning readiness</h3>\n  ...\n  <p><small>Source: ...</small></p>\n</div>",
   "covers": ["qid1", "qid2"], "sources": ["StatPearls, Ventilator Weaning — https://www.ncbi.nlm.nih.gov/books/..."]}
 ],
 "pointers": {"qid3": "pharm/NG-166_toxic-ranges-antidotes-2.html#existing-id"},
 "disputes": [{"id": "qid4", "key": "...", "source": "...", "says": "..."}],
 "skip": [{"id": "qid5", "reason": "..."}]
}
```
- Every row id must appear exactly once, in `covers`, `pointers`, `disputes` or `skip`.
- `html` must be one well-formed element whose outer tag carries `id` equal to the card's `id`.
- Several cards may share the same `after`; they are inserted in list order.

Then reply with only these counts: cards written, pointers to existing blocks, disputes (one line each), and skips.
