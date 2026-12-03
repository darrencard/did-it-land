# Changelog

## 0.3.7, 2026-12-02

- The read runs on landing-engine (github.com/darrencard/landing-engine, 0.1.0 at 919e574), copied unchanged into `scripts/landing_engine/` by its `tools/sync.py` and pinned by sha256 in `VENDORED.json`. `scripts/landing_brief.py`, `scripts/loop.py`, `scripts/checks.py` and the status code in `did_it_land.py` are deleted; `did_it_land.py` keeps the command line, the Markdown twin and the prose check. Step 3 of the one-engine plan.
- No output changes: the same status, reason, figures and flags for every bet (landing-engine MATCH-TEST.md, 24 of 24), the committed Acme sample rebuilds with only the version stamp changed, and records keep the `did-it-land` stamp in `computed_by`.
- The record is now read in the loop's order: only the keys before `landed`. did-it-land used only `brief`, `evals` and `cost`, so nothing it shows changes.
- Tests: the engine matches its pin, no old copy is back, and the stamp stays did-it-land's.

## 0.3.6, 2026-11-27

- Status cells never wrap to three lines: a watch row held past its target says why on a second mono line under its figure (`16.9% → 18.1% · TARGET 18%`, then `PAST TARGET · INSIDE NORMAL UPS AND DOWNS`), as the site's hero scorecard does, so no project name wraps at 1280 or 1100, and the status cell keeps only the status word and the cost word. The project detail's label column is 144px, so "ON THE DUE DATE" fits on one line. Tests.
- The six other projects fold as hairline rows: name, status word (and cost word) and a caret, under one "The other projects" label. No "PROJECT 0X" label and no large heading per project; opening a row shows the same detail as the open project. The page reads in 420 words unfolded. Tests: one heading, one row per other project, under 1,000 words unfolded.
- 12px floor: `floor_fonts` raises every size under 12px to 12px, and the page's own labels (What to do next, Decides, Due, the figure labels, owners and due dates) are 12px; no 11.5px text remains. The vendored files are unchanged. Test: no font size under 12px in the page CSS.
- Dates never break: every ISO date in the page's text sits in a `white-space:nowrap` span (attributes, code and the title keep theirs). Test.
- README opens with the vocabulary bridge, "A bet is a project you expect to move a number; its bar is the target its landing brief sets."; SKILL.md says "Use the user's word, project or bet; the record key stays `bet`."

## 0.3.5, 2026-11-27

- Text runs the full column: the heading, the lede, the next step, section text, notes and captions are as wide as the scorecard frame. The page's own CSS lifts every cap on text (the template's `.lede` 62ch, and this page's heading 22ch, figures 760px and checks 80ch; the readings table keeps its width) and sets `text-wrap: balance` on the heading and `pretty` on paragraphs; the vendored template is unchanged. Test: the page CSS sets no max-width on h1, .lede or p, and the override comes after the template's cap.

## 0.3.4, 2026-11-27

- Fix round 4: a watch row past its target says why under the status word, from the flag the read already sets (`past target · outcome fell`, `data out of date`, `data jumped`, `inside normal ups and downs`). The average before launch prints to as many decimals as the latest reading (`22% → 43%`, `16.9% → 18.1%`), one rule in code for the page and the Markdown twin. A lower-is-better number adds `LOWER IS BETTER` to its figure line, and the figure column prints numerals and uppercase words (`NO READING`). Tests for each.
- The scorecard draws every row on one scale (svgkit 1.2.0 `frame_domain`): each value as a share of its own target, so every target tick lines up and rows in different units read against each other. Marks that differ but sit close are drawn 4px apart in value order, so Job scheduler's 2,060 → 2,100 and Payment links' 18.1% against its 18% target read apart. No value changes.
- Rows stack when the frame is under 800px wide (a container query, as on the site), and the word column wraps at 180px.
- svgkit 1.2.0, vendored byte-identical from landing-loop 78784ef and pinned in `VENDORED.json`. Tests: no legacy svgkit primitive on the page (rendered with its DeprecationWarning as an error, and `legacy_in` empty), and every target tick in the frame at one x.

## 0.3.3, 2026-11-27

- The page leads with the scorecard in the grammar of the outcome scorecard on dacard.ai/update: one row per project with its name, a range line (grey dot the average before launch, the status dot the latest reading, a tick for the target, no band), `21.67% → 43% · TARGET 40%` right-aligned, and the status word, with the cost word as text where the cost check set one. Labels and figures are Geist Mono 12px and names Geist 14px as rendered; no text sits inside an SVG and no picture scales. The small multiples and the per-project time charts are gone; every reading still prints in each project's fold.
- Only the project named with `--bet` opens below the scorecard; the six others fold, and their rows stay on the scorecard.
- The noise check says "inside normal ups and downs", not "too close to call" (that word belongs to eval-kit): "Past the target of 18%, but inside normal ups and downs."
- The Markdown twin's table is the scorecard: project, `before → now · TARGET x`, status and the cost word.
- Plain words in the README and SKILL.md: project for bet, target for bar, the project file for the loop's record. SKILL.md tells Claude to use the user's own word if they say bet.
- svgkit 1.1.0, vendored byte-identical from landing-loop 0210218 and pinned in `VENDORED.json`. Tests: no text inside an SVG, no picture with a viewBox, label sizes only 12 or 14px in the CSS, no box inside the frame, one row per project with its figure line, status colour only in a row that prints the word, and only the focus project open.

## 0.3.2, 2026-11-27

- The HTML page follows the Landing Loop sample anatomy: the shared header (mark, DACARD, skill, date, version, blue Illustrative tag), the verdict as the heading ("Quote drafting landed. Job scheduler stalled. Five more are on watch."), every project's line as a small multiple with its status word, one next step (the stalled project first) with the decider in brass, then each project in two columns: its line against the target on the left, its figures and next step on the right. Checks and readings fold under each project; flag codes, brief files, slugs and the record key fold under "For your engineers".
- The signature picture: the metric over time, grey before launch and ink since, against the dashed target line and the due date, with the reading and the status word at the end. The target zone is neutral, never green; the scorecard's green healthy-side band is gone. A 720 wide variant for desktop and a 340 wide one for phones; each aria-label states the answer. Drawn with svgkit, vendored byte-identical from landing-loop and pinned in `VENDORED.json` under `landing-loop`.
- Public copy in plain words: project, target, too close to call, the data source. Held calls print plain reasons ("Past the target of 80%, but not called yet: the data source jumped.").
- The read's figures carry `series`, every reading up to the read, so the page draws the line and prints each point it draws. The `landed` key is unchanged apart from `computed_by`.
- Tests: the pictures draw only printed figures, green and red appear only beside the words landed and stalled, each aria-label states the answer, and public copy uses plain words; the vendored svgkit matches its pin. Two lint findings fixed.
- Fix round 2: no text under 11px at any width. The vendored template and svgkit stay byte-identical; `floor_fonts` raises their smaller sizes to 11px as the page is built, and each project's desktop chart is 640 wide, not 720, so its labels stay 11px in the left column. The header prints the plain name, "Did it land?"; the code name prints only for engineers ("Built by did-it-land 0.3.2.").
- Fix round 2: the Markdown twin uses the page's plain words: project, target, the number, the project file, AI usage per task, and the page's plain checks in place of flag codes. Flag codes, brief files and slugs move to a "For your engineers" section at its end. The README's sample output follows. Tests: no font size under 11px, the header's name, the 640 chart, and no "record", "bet", "bar", "PRD", "ARR" or "tokens" in the public copy of the page or the twin.

## 0.3.1, 2026-11-26

- README: install through the Landing Loop bundle (`/plugin marketplace add darrencard/landing-loop`, then `/plugin install did-it-land@landing-loop`), with the paste-in prompt kept for a standalone install.
- README: the repository is public, so the private-until-review notes are gone, and the loop is counted as eleven skills plus the Product & Technology Leader Report.
- README: one trademark line for Claude and Claude Code.
- The landed call prints cost-budget-check's own budget check beside it and in the next step ("decide whether to scale the bet, given cost is over budget"), cited from the record's `cost` key, never recomputed. The status still comes from the metric alone. `landed.cost_check` records the cited word.
- A next step is never dated before the read: due by the brief's date while it is ahead, else 14 days after the read (`landed.next_step_due`). The sample's quote-drafting step is due 2026-12-10, not 2026-11-15.
- Sample: `examples/acme/sample.py` starts from cost-budget-check's record (`examples/acme/upstream/`) and writes the page, its Markdown twin `did-it-land.md` and the record; a test checks all three byte for byte. `read --md` writes the twin.
- Sample: Acme's pre-launch quote draft readings have a realistic spread (3.83 points), so the move to 41% is 5.05 times the spread, not 25. The 43% read, 41% at the date and the 40% bar are unchanged.
- The page opens with a five-line summary and folds each bet's figures under a details toggle. Selection and focus print in ink, not the template's green. Check chips print in ink.
- The test fixture's other-squad owners read "Lead, Payments squad" and the like; the README labels it a second fixture, separate from the canonical sample.
- Each entry script checks for Python 3.11 first and says "try python3.12".

## 0.3.0, 2026-11-26

- Sample: `examples/acme/did-it-land.html` reads the seven canonical Acme briefs, and `examples/acme/landing/quote-drafting.json` holds the `landed` key. A test regenerates both from the README command byte for byte.
- The page now uses the Leader Report template's own stylesheet (scorecard rows, bullet range line, status marks), so it is the same brand family as the deck.
- `read --bet` and `--html`; an optional `slug` per bet; the record's brief path is relative to the working folder.

## 0.2.0, 2026-11-26

- Step 4 of the Landing Loop: `read --loop` reads each bet's `landing/<bet>.json`, writes only the `landed` key with every figure as value, unit, source, window and as_of, and keeps every other key as it was. `evals` and `cost` show as context; a cost over the brief's budget is flagged; a brief edited after the record opened holds landed.
- Live data first: the Leader Report's PostHog, Amplitude, Mixpanel and Stripe collectors, vendored unchanged at a pinned commit, feed `from_run.py`. CSV stays the fallback.
- `read --out` writes one self-contained HTML page in the Leader Report style, with the Markdown twin and JSON.
- The brief parser, collectors and template are pinned by hash in `VENDORED.json`.
- Fixes: an ISO week label ("2026-W47") is no longer read as its Monday; an outcome with no reading since launch is flagged instead of failing.

## 0.1.0, 2026-11-26

- First version: landed, watch or stalled from the brief's bar and date, with noise, source health, coupling and integrity checks, and the overclaim check.
