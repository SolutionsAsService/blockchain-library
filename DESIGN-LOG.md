# DESIGN-LOG: Blockchain library front end

Run: DADA, Full, Adaptive, lean cost. Brief: a front end to filter and search the repository's research-paper PDFs, loaded from GitHub; reorganise the repository; make it deployable on Shadw.
Honesty note: this log was written after the build, from what was decided and measured while building. It is not a contemporaneous record, and one panel round was run, not the two quiet rounds a Full run needs.

## 1. Traversal Plan

**Mode:** Adaptive, because the audience is people looking for a paper. **Run type:** Full (an existing repository of files, a new front end). **Cost:** lean: four Haiku seats, one WHOLE round, fixes measured afterwards.
**Tooling:** `pick_panel.py` (seats), four sub-agents (one per seat, verdicts filed to a panel directory), headless Chromium via Playwright (measurements), `check_floor.py` (Mobile Floor), `_src/check.py` (the site's own figure check), `pdfinfo` and `pdftotext` (poppler). No graph tool; the Frontier is a table here.
**Seed (labels copied from `references/anchor-graph.md`):**
Stance: MAYA: Most Advanced Yet Acceptable (Raymond Loewy) → Rule: Grid Systems in Graphic Design (Josef Müller-Brockmann) → Rule: International Typographic Style (Swiss Style) → Breaker: Alexey Brodovitch (Kerry William Purcell); counterpoint by dotted edge: Brodovitch "expressive editorial counterpoint to" International Typographic Style.
**Panel (from `pick_panel.py`, 4 of its 5 seats, plus Krug):** Debord (claims), Mace (access), Cairo (evidence), Krug (usability; the dotted pair is Krug and Debord). Shklovsky, Holmes and the rotation seat were not seated, which is the lean setting's choice.

**Palette source:** the brand colours of nine well-known chains, one per topic (see Decision Record M2).
**Site pages (a multi-page site):** home, library, topics, nine topic pages, about, 404.

### Frontier
| Candidate | Reached via | From anchor | Status |
|---|---|---|---|
| Reorganise 353 files into topic folders | Grid Systems: one rule, applied to the repository | Grid Systems | TAKEN (M1) |
| Chain of nine topic blocks as the landing graphic | Brodovitch scale, against the Swiss grid | Brodovitch | TAKEN (M3, BREAK) |
| Palette from the topic | MAYA acceptable pole | MAYA | TAKEN (M2) |
| Library with search, filters, hash-state URLs | Swiss: information first | Swiss Style | TAKEN (M4) |
| Search above the chain on the first screen | Krug F1 | MAYA | DEFERRED (breaks the First screen rule on a phone: the chain's bottom edge is at 786 of 812) |
| Dark theme for inner pages | Dotted counterpoint | Brodovitch | DEFERRED (the home is dark by design; inner pages are light) |
| Read-in-browser verification on GitHub | Debord F1 | none | OPEN until `papers/` is pushed |

## 2. Decision Records

### M1: Reorganise the repository (KEEP-THE-RULE)
Depends on: none. Anchors: Stance MAYA; Rule Grid Systems in Graphic Design.
Intent: 353 files sat in the repository root. Move them under `papers/<topic>/` with a rule, so every file has one address.
Formal argument: the claim is that a visitor can find a paper by topic; the ground is nine folders of 25 to 54 papers; the warrant is Müller-Brockmann's one grid for all content.
Alternatives rejected: by year (a third of papers have no reliable year); by author (not recoverable from the files).
Consequence: every old file path changes, so old links to a root file break. 18 byte-identical copies went to `papers/_duplicates/` rather than being deleted. Four slide decks, three code files, one image and one partial download went to their own folders.
Fence: the rule that files stay where authors put them exists for links; it is broken on purpose.
Advanced pole: a Merkle-style root for every topic. Acceptable pole: plain folders a person can browse on GitHub.

### M2: Palette from the topic (KEEP-THE-RULE)
Depends on: M1. Anchors: MAYA; Grid Systems.
Source: the brand colours of nine blockchains, assigned by hue. bitcoin `#F7931A`, ethereum `#6F86F0`, consensus `#00E0CA`, scaling `#E6007A`, privacy `#58BF00`, security `#FF3B4A`, platforms `#15BDFF`, industry `#9B5CFF`, foundations `#A6A9AA`. Grounds: night `#0a0e17`, block `#121826`, paper `#f6f4ee`, ink `#121722`.
Measured: minimum pairwise ΔE (CIE76) 40.3; the weakest hue against the night ground is 4.3:1 (scaling). Each topic also has its own glyph shape (circle, diamond, triangle, square, hexagon, cross, star, bars, ring), so colour never carries meaning alone.
Alternatives rejected: a house paper-ink-accent palette (the brief says a palette comes from the topic); a single chain's colour (one hue for nine topics).
Consequence: the first set clashed (ΔE 21.6 between bitcoin and industry); industry and platforms were changed to reach 40.3.
Reception dial / poles: Advanced pole: nine saturated hues on a dark slab. Acceptable pole: the paper ground and ink text of the inner pages.

### M3: The landing is a chain of nine topic blocks (BREAK)
Depends on: M1, M2. Anchors: Breaker Alexey Brodovitch; counterpoint, by the dotted edge, International Typographic Style; Rule Grid Systems.
Intent: the first screen shows the whole library as nine blocks, one per topic, each with its count, a year strip, a topic root and a link; the graphic summarises every topic of the site.
Alternatives rejected: a cloud of 335 dots (overplotted, fails the legibility rule); a single chart of one topic.
Consequence: the block code reads as data until a visitor learns it is a link (Krug F7).
Fence: the Swiss rule that a grid carries content quietly; the blocks are loud on purpose.
Advanced pole: a repository drawn as a chain. Acceptable pole: nine labelled, linked blocks on a regular grid.
Measured: bottom edge of the chain 728 px at 1280 × 800 and 786 px at 375 × 812; no sideways scroll; a complete figure at both sizes (the phone gets two columns and a shorter subline).

### M4: The library (KEEP-THE-RULE)
Depends on: M1, M3. Anchors: International Typographic Style; MAYA.
Intent: search, topic checkboxes, estimated-year range, length, sort, Random paper, state in the URL hash, "Show more" in batches of 40; each paper has Read (pdf.js viewer on the raw GitHub URL), Download and GitHub.
Alternatives rejected: a server (the site must be static); embedding the PDFs (raw GitHub serves them as `application/octet-stream`, so a viewer is needed).
Consequence: the catalogue loads as JSON, so the library needs JavaScript; a noscript note points to the topic pages, which list every paper.

## 3. Panel Reports

### Panel, WHOLE, round R1 (artifact: `site/` served locally; screenshots `bc2-d.png`, `bc2-m.png`, `bcl-d.png`, `bcl-m.png`)
Verdicts were written to files by each seat and collected from the directory. All four reported.
| Critic | Anchor used | Observed in the work | Verdict | Requested change |
|---|---|---|---|---|
| Critic: Usability (Krug) | Don't Make Me Think | Five-second test passes on what the site is, fails on what to do next; search sits below the chain | OBJECT | F1 to F7 below |
| Critic: Provocateur (Debord) | The Society of the Spectacle, Thesis 4 | Read links point at `papers/` paths not yet on `origin/master`; "Merkle root" overclaims | OBJECT | F1 to F6 |
| Critic: Inclusion (Mace) | Principles of Universal Design | Read from source only (the seat's browser could not reach localhost): filter toggle hidden at 641 to 980 px; focus ring contrast | OBJECT | F1 to F7 |
| Critic: Evidence (Cairo) | How Charts Lie | Counts, page totals and roots reproduce; the About command does not, because of an uppercase `.PDF` | OBJECT | F1 to F5 |
Andon pulled: no. The panel directory is outside the repository; the seat files were not committed.

#### Resolutions, round R1
| Finding | Resolution |
|---|---|
| Cairo: About command misses `DIGIcash_Chaum…PDF` and names no folder | ADAPT (M5): `find . -maxdepth 1 -iname '*.pdf' -exec sha256sum {} +` after `cd papers/<topic>`; run for privacy, it prints `4784ddcfad09`, the printed root |
| Cairo + Debord + Krug: "Merkle root" is a flat SHA-256 over sorted hashes | ADAPT (M5): called "topic root" everywhere; the block says `root #…` |
| Cairo + Debord: the year rule is stated as "first page" and "first two pages" | ADAPT (M5): the footer says first two pages |
| Debord: Ethereum white paper shows "c. 2009" (the date it cites) | ADAPT (M5): hand-set year 2014 in `YEAR_OVERRIDE` (`_src/topics.py`); other cited-date errors may remain, which the About page says |
| Debord + Krug: bars say 2005 to 2019 while papers go back to 1985 | ADAPT (M5): the strip now runs 1985 to 2019 |
| Debord: "The topic is the folder" against "assigned by keyword scores" | ADAPT (M5): one sentence: the folders were filled by keyword scores, then corrected by hand |
| Krug: the code is unlabelled | ADAPT (M5): the block reads `root #…` with a tooltip |
| Krug: hints differ between desktop and phone | ADAPT (M5): both say "open it in the library" |
| Krug: blocks do not read as links | ADAPT (M5): an arrow on each block (not on phones, where it caused a 3 px sideways scroll) |
| Krug: search sits below the chain, off the first screen | DEFERRED: moving it above would push the chain's bottom edge past the fold on a phone (786 of 812 now) |
| Debord: Read and Download point at paths not yet pushed | DEFERRED until push, then verified live (see section 6) |
| Mace: filters unreachable at 641 to 980 px | ADAPT (M5), and the premise was confirmed in the CSS (toggle shown only below 641 px while the panel was hidden below 981 px) |
| Mace: focus ring 2.15:1 on paper | ADAPT (M5): a dark 3 px outline plus a white and orange ring, so it reads on any ground |
| Mace: panel opens above the button and Tab skips it | ADAPT (M5): focus moves into the panel when it opens |
| Mace: forty identical "Read" links per page | ADAPT (M5): hidden title text in each link, so the name is "Read: <title>" |
| Mace: filter groups are bare bold text | ADAPT (M5): fieldset and legend |
| Cairo: `check.py` guards neither page counts nor years | DEFERRED: the figures were audited by hand this round (Cairo reports they reproduce); automated checks are the next addition |
| Mace: reduced motion and forced colours untested | DEFERRED: no animation was added beyond scroll behaviour; not tested |
Found by me, not the panel: ticking "Bitcoin" (32 papers) showed 127 results because the filter also matched keyword-scored secondary topics; the filter now uses the folder only, so the count beside the checkbox equals the result (32 of 32). The panel's three measuring seats all missed it, and Cairo reported the per-topic counts as matching.

## 4. Anchor Ledger
| Anchor | Role | Status | Evidence | Note |
|---|---|---|---|---|
| MAYA: Most Advanced Yet Acceptable (Raymond Loewy) | Stance | KEEP | Survived Krug F7 and Mace F1 as defects to fix, not as a reason to drop the chain | Both poles named in M1 to M3 |
| Grid Systems in Graphic Design (Josef Müller-Brockmann) | Rule | KEEP | Survived Cairo F1: one rule for every folder, root recomputed for all nine | |
| International Typographic Style (Swiss Style) | Rule | KEEP | Survived Debord F6 after the filing rule was made single | |
| Alexey Brodovitch (Kerry William Purcell) | Breaker | KEEP | The chain survived Krug F1 and F7 (search above it was refused for the fold) | Dotted counterpoint applied: the inner pages are quiet Swiss pages |

## 5. Compliance Check
- [x] Tooling inventory done (see the Traversal Plan; no graph tool available).
- [x] Mode stated with the reason.
- [x] Panel seated from `pick_panel.py` (4 of its 5; Shklovsky, Holmes and the rotation seat not seated, by the lean setting) and Krug added; each seat was briefed from its seat file. Bound: lean; the person did not name one.
- [x] Seed with exact labels, a dotted-edge counterpoint and a Frontier.
- [x] Run type stated; no freeze applied.
- [x] Mobile Floor measured at the final state with `check_floor.py`: 12 of 12 at 360, 390 and 430 px. R0 was not run on an inherited page (there was none). A real phone was not used. Every page was also checked for sideways scroll at 360, 390, 430 and 768 px.
- [x] Shadw- and Vercel-configured: root and inner `vercel.json`, `fluid.json`, root redirect, root-anchored `.vercelignore`, absolute `og:image`, all checked by `_src/check.py`.
- [x] Palette derived from the topic; ΔE 40.3 minimum; contrast measured on the night ground (4.3:1 for the weakest); glyph shapes for each topic. Light-ground contrast is checked in `check.py` for each topic's ink on its wash.
- [x] The landing leads with one figure that summarises every topic, bottom edge 728 and 786 px at the two sizes.
- [x] One BREAK move (M3). Decision Records written, though after the build, as the honesty note says.
- [ ] S2 not met: no second WHOLE round; the fixes in M5 are measured, not re-judged.
- [ ] S3 not met (needs two quiet rounds).
- [ ] S4 not run: the boldest move (M3) was not pushed further.
- [x] Every printed figure re-measured at the final state: counts and roots by `check.py`; the About command was run for the privacy topic and printed the printed root.
- [ ] Ledger: not yet imported (needs the DADA repositories; done after the push).

## 6. Open frontier and what I could not test
- Resume point: a second WHOLE round by Krug, Mace, Cairo and Debord on this final state (setting `full` would close S2 and S3).
- Read, Download and GitHub links: tested against GitHub after the push (see the final report), not before.
- Not tested: a screen reader, forced colours, reduced motion, a real phone, keyboard use of the library on a real browser beyond one scripted focus check.
- `blockchain.shadw.app`: the first Shadw build failed on two over-long file names (fixed after the build log was pasted); a second build has not been seen.

## Graph amendments (double loop)
The criterion held (MAYA worked as a test for the chain). The panel failed once: three measuring-style seats did not catch that a topic's count and its filtered result disagreed, because none was asked to click a filter and compare. Amendment: add to the Evidence seat's duties on any faceted browser, "tick each facet and compare the result count with the facet's printed count".
