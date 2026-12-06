# Build log

The build log of smaihda-hub, kept by the rules of `docs/maintenance/build_prompt.md`. It holds the section of the current build chat (what was asked, what was built, each decision with its source, each check with its result), the list "Requests for later versions" with the open requests only, and one current section "Next step", which replaces the one before. At the start of each build chat the finished section of the build before moves verbatim to `docs/history/build_log_v<version>.md` (from v1.4.0, E6). Sources: USER (Johan Öberg), METHOD (the S-MAIHDA preprint and SI-B of the ESS preprint), ESS (the ESS application), VT (the waiting-time study). The history: `docs/history/build_log_v1.0.0.md` (the design and build of v1.0.0) and one file per later release; the notes and checklist of each release are in `docs/releases/`.

## 2026-12-06. Build chat 14: v1.5.0

Asked (USER, `docs/releases/v1.5.0_task.md`): a design with one grouping (the areas alone or the sociodemographic strata alone) from published one-way tables, with a checked route from a table in a PDF (items a to e); items 11 and 12 of the review of STOP B of v1.4.0 (f); two corrections of the user guide (g); how a chat starts (h, replaced by j); the diagram, the table of mistakes and the glossary (i); the stops committed on the branch (j); the checks for a plan at STOP A (k). The plan: `docs/releases/v1.5.0_stop_a.md`, approved by Johan on 2026-12-06 after two rounds of review, with the adjustments of round 2 recorded in round 3. Version: minor.

The checks of the release of v1.4.0 (build prompt, "After Johan's release", step 1), 2026-12-06, all passed: the tag `v1.4.0` on the target `af5bac5`; `main` `863a861` a merge commit with parents `d55fa55` and `e809a8e`, the target its ancestor; `engine/` on `main` at `1ec2dc4`; `release assets` run 47676819025 passed with `head_sha` the target, the release body equal to the notes file, line endings aside, and the three assets equal to the checklist; the golden job on the tag, run 47676818999, passed (24 passed, 3 ESS tests skipped, stress 6 of 6); squash and rebase merging off; private; a fresh clone of the tag 0 problems against its manifest; the project instructions equal to `docs/claude/project_instructions.md` at the tag (`diff`); `claude/HUB_changelog.md` names v1.4.0.

Decisions (USER, 2026-12-06): D1 to D14 of the plan, with decisions 1 to 5 of round 1 and the adjustments 1 to 7 of round 2. The map base of BMC Fig. 2 is Lantmäteriet open data under CC0 (D14).

Package a (items f, g, i, j, k; USER): `python -m hub.manifest --tested <SHA>` with `tests/unit/test_release.py` (6 checks on a git repository of the test). Run on the history of v1.4.0 it finds both items of the review of STOP B on the first tested commit `1e3ebc8` (the checklist of v1.4.0 in its tree, CHANGELOG dated 2026-12-05 on a commit of 2026-12-06) and none on the tested commit `f39713e`. The user guide corrected (g) with its glossary (i.4). The diagram `docs/figures/hub_overview.svg` in `README.md` and `docs/maintenance/README.md` (i.1), the table "When something goes wrong" (i.2). A chat reads its prompt itself, with pasting as the fallback; build prompt 4.1, review prompt 2.1, analysis review prompt 1.2; the task, the plan and the report of STOP B committed on the branch (j); the checks for a plan at STOP A (k). `tests/unit/test_docs.py`: 15 new checks, each with planted errors and a clean control (43 of 43). The check that a file of the stops outside `docs/releases/` is listed by the manifest is in `tests/unit/test_docs.py` (section 2 holds the records), not in `tests/unit/test_review_tools.py` as the plan said. Fast tests 18 of 18.

Package b (task item a; D1, D4 and D7, adjustments 3 and 5; USER): the field `design` (V25) in `hub/spec.py`, with the refusals of each design table-driven in `tests/unit/test_scope.py` (22 planted, clean controls of both designs and of two_level), not in `tests/unit/test_spec.py` as the plan said, since that test holds the refusals with their questions. Two refusals beyond the list of D1, by check 11 of the review (a field that changes no output is refused): `figures.examples`, `figures.colour_group` and `area.group` in design areas, `figures.colour_group` in design strata; and a two_level spec without a dimension, which points to design areas. The request, form version 3: the design, the published table, rows by design, an older form read with two_level. The specification template named section 1 of the request for the mode, and the required fields of `docs/how_the_hub_works.md` sections 1 and 3 for the language and the direction (sections 2 and 5): corrected, and the check of item g reads continued YAML comments. Fast tests 18 of 18.

## Requests for later versions

v1.5.0: a design with one grouping (areas alone or strata alone) from published one-way tables, with a checked route from a table in a PDF; Johan gives the task in a new build chat after the release of v1.4.0.

From the review of STOP B of v1.4.0 (Johan, 2026-12-06), items 11 and 12:
- A check that the tree of a tested commit holds no filled checklist of its own version.
- A step in `docs/maintenance/release_checklist.md` that a tested commit made again after a review updates the date of its CHANGELOG entry.

Minor versions or later, toward a tool for quality data in general (`task_v1.3.0.md`, section 9; USER, STOP A of v1.3.0):
- **G1. Many areas.** Health centres or municipalities give far more than 25 areas; the layout of the report sheet and of the figures is then the first limit (P1 and P3 to P6 below).
- **G2. A unit that is not a person, in the method.** Beyond the sentence of W2: whether the reports should treat dependence between the units of one person. A question of method for Johan and Juan Merlo.
- **G3. Outcomes other than a binary share.** Rates per population and medians (for example the median waiting time). A decision on whether the hub takes them on; a new measure must come from the engine or from SI-B of the ESS preprint, so it may need a release of the engine.
- **G4. Time.** Pooling is the only option; one analysis per period with a comparison across periods builds on `hub.compare_results` and `source.breaks`.
- **G5. Other publishers.** Kolada, Vården i siffror and the national quality registers; profiles and tests built on real exports from them, under their licences.

Minor versions or later, decided when the data of the ST project show what is needed (unchanged from v1.0.0, sections in `docs/history/build_log_v1.0.0.md`):
- P1 and P3 to P6, the layout for many areas and strata (section "Step 4 STOP", "The scope of v1.0.0"). P3 is one sheet per group of areas.
- P8, benchmark and strategy, v1.1.0 (section "Build chat 6").
- Whether a category must state its text in running text, now its label in lower case by default (section "Build chat 7").
- The requests of the scope of v1.0.0, as the closing section of the request template states them since v1.1.0: a full report in Swedish (the report sheet is Swedish since v1.1.0), neutral wording of a direction that is not a judgement, a strategy worded from the benchmark, other presentations of many areas.

## Next step

State (2026-12-06, build chat 14): packages a and b committed; next, package c (the route from a PDF table).
