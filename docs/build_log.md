# Build log

The build log of smaihda-hub, kept by the rules of `docs/maintenance/build_prompt.md`. It holds the section of the current build chat (what was asked, what was built, each decision with its source, each check with its result), the list "Requests for later versions" with the open requests only, and one current section "Next step", which replaces the one before. At the start of each build chat the finished section of the build before moves verbatim to `docs/history/build_log_v<version>.md` (from v1.4.0, E6). Sources: USER (Johan Öberg), METHOD (the S-MAIHDA preprint and SI-B of the ESS preprint), ESS (the ESS application), VT (the waiting-time study). The history: `docs/history/build_log_v1.0.0.md` (the design and build of v1.0.0) and one file per later release; the notes and checklist of each release are in `docs/releases/`.

## 2026-12-07. Build chat 15: v1.6.0

Asked (USER, `docs/releases/v1.6.0_task.md`): the proposals of the analyses and reviews of 2026-12-07 (Johan's message with chats 1 to 7, and issue #9 with its two comments), merged into one task, and a way of building that saves minutes of GitHub Actions. The plan: `docs/releases/v1.6.0_stop_a.md`, round 2 (`9a5554f`) approved by Johan on 2026-12-07 after one review of round 1 (`d4b659d`), with no second review. Version: minor. Built in packages 0 to 5. The thread ran in the cloud environment `Default` of the project of Claude Code, which it began in before Johan chose `smaihda-hub` for the project.

The checks of the release of v1.5.0 (build prompt, "After Johan's release", step 1), 2026-12-07, all passed: the tag `v1.5.0` on the target `12ce2b3`; `main` `9f54a85` a merge commit with parents `863a861` and `3c0ddae`, the target its ancestor; `engine/` on `main` at `1ec2dc4`; `release assets` run 47792782023 passed with `head_sha` the target, the release body equal to the notes file, line endings aside, and the three assets equal to the checklist; the golden job on the tag, run 47792782082, passed (28 passed, 3 ESS tests skipped, stress 6 of 6); squash and rebase merging off; private; a fresh clone of the tag 197 files, 0 problems against its manifest; the instructions of the project of Claude Code equal to `docs/claude/project_instructions.md` at the tag (`diff`); `HUB_changelog.md` of the project names v1.5.0.

Decisions (USER, 2026-12-07): D1 to D23 of the plan. D20 (Johan's choice "Ändra flödet och testa lokalt"): the private repository had used about 1,800 of the organisation's 2,000 job-minutes a month from 2026-12-01 to 07, mostly by the push and pull_request runs of each push to a branch with an open pull request, the fast job of each dispatched run and a golden job per package and round. The fast job therefore runs on a pull request and a push to `main` only (package 0), each package is tested in the session of the build with the ESS stratum table, and the golden job runs on GitHub on the tested commit and the tag. The commit of round 2 of the plan carried `[skip ci]` and started no run.

Package 0 (D20; USER): `.github/workflows/tests.yml` runs on a push to `main` or of a tag `v*`, a pull request and a dispatch; the job fast on a pull request and a push to `main` only, the job golden unchanged (a tag or a dispatch); a group of concurrency per workflow, event and ref, which stops an older run of a pull request only. `tests/unit/test_workflows.py` check 5 reads the triggers and evaluates the conditions of both jobs and of `cancel-in-progress` for a push to `main`, to another branch and of a tag, a pull request and a dispatch, with three planted errors (the push of every branch, the condition of fast of v1.5.0, which ran it on a dispatch, and `cancel-in-progress` for every event): 21 of 21. `docs/how_the_hub_works.md` and the docstring of `tests/run_tests.py` say when the jobs run. Fast tests here 20 of 20. The golden group was not run for this package, since its diff touches no file that a golden test runs; package 1 runs every test.

## Requests for later versions

Found in v1.5.0 (build chat 14), not changed:
- `hub/ingest.py` defines the label A9 twice in its docstring (v1.2.0, item 2, and v1.3.0, R1).
- Check (1) of `hub/pdf_table.py` rounds the share with Python's formatting (half to even on a float), so a source that rounds half up stops at an exact tie (1/8 printed as 13 percent). The extraction stops, so no wrong number passes (the review of STOP B of v1.5.0, N2).
- `templates/request_fields.yaml`, Appendix B: "Example areas", "Order of categories in the figures", "Group of areas to colour" and "Dimension for the pair of clearest modifications" do not say "design two_level only"; the analysis guide covers it (round 2 of the review of STOP B of v1.5.0, n1).
- `tests/matrix/test_matrix.py`: the planted check of F1 runs only where the design is areas and the caption of Figure S9 is the one of v1.5.0; if the caption changes, the check disappears without a failure. Assert that it ran (round 2 of the review of STOP B of v1.5.0, n2).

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

State (2026-12-07, build chat 15): package 0 of v1.6.0 committed. Next, packages 1 to 5 in their order (`docs/releases/v1.6.0_stop_a.md`, section 5), each tested in the session of the build with the ESS stratum table.
