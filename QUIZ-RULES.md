# Study Hub quiz rules: questions and answers

Caroline asked on 4 Dec for one rule sheet that both Claude and Codex follow when they add or change quiz questions.
A copy lives in her Google Drive ("Study Hub quiz rules - questions and answers", https://docs.google.com/document/d/1WzsctcCRZgp_zQPzKp1VDIwXWX8jqkKJqeTZM-f-S0o/edit). This file in the repo is the working copy.
If the two disagree, this file wins; update both.

## 1. The answer key follows her textbooks
- Her textbooks decide the key:
  - NUR 234 maternity: Pillitteri and ATI Maternal Newborn.
  - NUR 235 pediatrics: Pillitteri and ATI Nursing Care of Children.
  - NUR 198 and NUR 258 med-surg: Brunner & Suddarth and ATI Med-Surg.
  - NUR 175 mental health: Videbeck and ATI Mental Health.
  - NUR 125 fundamentals: Kozier and ATI Fundamentals.
- A newer guideline can appear as a side note, never as the key.
- Her standing rules:
  - Diabetes insipidus: sodium is HIGH (hypernatremia).
  - Boggy uterus pushed to the right: empty the bladder first, then massage. Boggy and midline: massage first.
  - PPH and cord prolapse include oxygen by mask.
  - Late decelerations follow ATI's decelerations section.
  - The heart-point mnemonic is "All People Enjoy Time Magazine". Never "APE To Man".
- **A key that looks wrong goes to Caroline. Do not change it yourself.** The one exception is a key that breaks one of the rules above. List the question id, the key, the source and what the source says.
- A question with no keyed answer or no rationale is not finished: fix it or remove it. Never publish a blank one.
- Every select-all question says "Select all that apply".
- A "pick N" question must have exactly N right answers.

## 2. Every answer choice is explained
- The rationale ("why") explains the right answer.
- **Every wrong choice gets its own one or two plain sentences (about 12-45 words) on why it is wrong for this stem.** Caroline, 27 Nov and 3 Dec: "Incorrect answers need explained".
  - Explain the choice itself. Don't copy a sentence of the rationale.
  - No "this option", no "the correct answer is", no letters (choices get shuffled).
- Explanations live in `assets/quiz-study/feedback-*.json` (`options[i]` for choice i).
- After adding questions:
  1. `python3 tools/add-feedback-rows.py` (every multiple-choice question needs a row, or it shows no "Incorrect answers" panel).
  2. `python3 tools/choice-explain-batches.py --report` must show 0 empty slots for the new questions.
  3. Fill them with `tools/apply-choice-explanations.py`.
- The right answer must not always be "A": run `python3 tools/shuffle-choices.py` on new questions.

## 3. Every question points to where it is taught
- "Where this is taught" must land on the **exact block** that states the tested fact. Caroline, 3 Dec: "Precise."
  - Never a page top, a whole module section, a page made for the quiz, the gallery, or an arcade/quiz block.
- Pointers live in `tools/quiz-pointer-precise.json`. Only ids listed there have been checked by someone.
  - After adding questions, run `python3 tools/refine-quiz-pointers.py --review DIR --unreviewed` and choose a block for each one.
  - Then run `python3 tools/build-quiz-pointers.py --compile`, then `--check`.
- **No guide teaches the fact?** Write the teaching; never leave a weak link.
  - Write a card on the right guide page; follow `tools/gap-teaching-brief.md`.
  - Insert it with `tools/insert-gap-cards.py`.
  - Sources, in order:
    1. Her textbooks.
    2. **When in doubt, look it up on the web** (Caroline, 4 Dec: "do the google" / "when in doubt"), scholarly sources only: StatPearls/NCBI, PubMed/PMC, CDC, AAP, ACOG, AHA, NIH, FDA labels.
    3. Never Wikipedia, Healthline, WebMD, Nurseslabs or Quizlet.
  - A drawn infographic is welcome. Make it as detailed as possible, with labels at least 14 in viewBox units, on a page that loads `absn-diagrams.js`.
- A bedside test or assessment named in a question needs an `article.tst` card on `bedside-tests.html`.

## 4. How questions look
- Spell out each clinical acronym or initialism the first time it appears on each card or question, followed by the abbreviation in parentheses. Start fresh on the next card or question. If a question tests the meaning of the abbreviation, spell it out in the answer feedback.
- Question text is plain text, plus b/i/br/`span class` at most. Never wrap it in a paragraph (p) tag. Check with `python3 tools/check-quiz-markup.py --check`.
- **Lab values:**
  - A question that gives a lab value shows its normal range.
  - Vital signs get no normal line.
  - A question that asks what normal is gets none.
  - Run `python3 tools/add-lab-normals-and-temps.py`.
- **Temperatures:** every °C shows its °F, for example 38°C (100.4°F).
- **Card text:** at least 12px on a phone (no `<small>` inside cards). Nothing may scroll sideways. Tap targets at least 44px.
- Quiz filter buttons are never greyed out or disabled.

## 5. Where a question lives
- **Copies:** a question appears in every copy of its bank:
  - the course quiz (`nur234/235/258-quiz.html`);
  - the module bank (`nur258-qbank.js` or the NUR 235 module page `#qbank`);
  - the Mega Quiz (`super-mega-quiz.html`).
  - Change one copy, change them all.
- **`src`:** each question carries a `src` naming where it came from, such as a lecture, slide deck or her Quizlet set.
- **Duplicates:** one question, one copy per bank. Caroline, 4 Dec: "Deduplicate and also near duplicates."
  - Before adding, and after every batch, run `python3 tools/dedupe-questions.py --report` (add `--min 0.70` for near duplicates).
  - A near duplicate tests the same fact with the same key in other words. Keep the copy that is also in its course quiz, else the one with a `src` and the fuller rationale; record the removal in `tools/dedupe-decisions.json` (Mega Quiz by `qid`) and run `--apply`.
  - Not duplicates: the same question under two courses, the same item on two NUR 258 module pages, and look-alike stems with different right answers (four-client priority items, case questions asking about each disease in turn).
- **Finally:**
  - Run `python3 tools/refresh-site-counts.py` and `python3 tools/build-search-index.py`.
  - Merge to `main` and push. GitHub Pages serves `main`.
