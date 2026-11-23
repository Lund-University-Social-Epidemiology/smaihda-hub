# Build log

The build log of smaihda-hub from v1.0.1 on, kept by the rules of `docs/maintenance/build_prompt.md`: one section per build chat, of at most about one page (what was asked, what was built, each decision with its source, each check with its result), the list "Requests for later versions" with the open requests only, and one current section "Next step", which replaces the one before. Sources: USER (Johan Öberg), METHOD (the S-MAIHDA preprint and SI-B of the ESS preprint), ESS (the ESS application), VT (the waiting-time study). The build of v1.0.0, from the design to its release, is in `docs/history/build_log_v1.0.0.md`, and the notes and checklist of each release are in `docs/releases/`.

## 2026-11-22. v1.0.0 released

Release `v1.0.0` on `6cfd49a94213aa74c57c5f545bc82d45a9098404`, published by Johan on 2026-11-22, with the engine smaihda v1.10.0 (`1ec2dc4`). Checked in step 5 by build chat 8 (the tag, the merge into `main`, the submodule, the notes, the attachments, the golden job on the tag, the visibility, a fresh clone), and its record merged into `main` as `1554eb6`: `docs/history/build_log_v1.0.0.md`, section "Build chat 8".

## 2026-11-23. Build chat 9: v1.0.1

Asked (USER): requests 1 to 4 of the build log of v1.0.0 and decisions 5 to 7 of 2026-11-23, which make the hub project hold only its instructions, `claude/HUB_changelog.md`, `claude/HUB_registry.md` and its files; the task `task_v1.0.1.md` with build prompt 3.0 and review prompt 1.0. A patch: no reported number, key or format of the locked results changes, and `KEYS.md` is unchanged.

| Step | Decision (source) | Check and result |
|---|---|---|
| Environment | Clone of `main` (`1554eb6`), engine `1ec2dc4`. R installed with `apt-get install --no-install-recommends r-base-core r-cran-lme4` (50 packages), since the install of `setup.sh` with the recommended packages (784) did not finish in 35 minutes here; `setup.sh` then found R and lme4 and passed. A faster `setup.sh` is a request (USER) | Python 3.13.18, the pinned packages of `requirements.txt`; R 4.3.3 with lme4 1.1.35.1, Matrix 1.6.5, MASS 7.3.60.0.1, lattice 0.22.5, nlme 3.1.164, boot 1.3.30 (also minqa 1.2.6, nloptr 2.0.3, Rcpp 1.0.12, RcppEigen 0.3.4.0.0), all from the Ubuntu 24.04 packages |
| Prompts | `docs/maintenance/build_prompt.md` (3.0) and `review_prompt.md` (1.0) committed verbatim, then corrected in a second commit: the ESS stratum table is the project file `ESS_tabla_estratos_n_casos.csv`, and the review chat fetches the tag of the release in force, without which `git diff <tag>` fails (tried). Versions stay 3.0 and 1.0, since neither has reached `main`; a version changes when a changed prompt reaches `main` in a release (USER) | `117a108` (verbatim, SHA-256 equal to the attachments), `ff98cbe` |
| Request 1, one period | Rule a: with one period the reports leave out the area-periods reported or not and the anomaly rule. Rule b: masked cells, additivity, Tables A and SI-3, Figure 1 and the H5 label count areas and strata. `hub/spec.py` V9 (USER) | Golden Malmö: the full report, sheet, data report, analysis log and Figure 1 name no area-period (clean control); the sentence of v1.0.0 "0 area-tables were not reported" planted on the sheet is found. Wording test: a fifth base, the long table with one quarter and masked cells |
| Request 2, count of one | Every count before a fixed plural takes the singular after 1, in every generator (USER) | The wording test renders each base with every count set to 1 (full report with tables and captions, sheet, data report, Figure 1): no finding; the sentence of the request planted with the golden VT words ("1 stratum-months in 1 region-months, 1 contacts") is found, 3 findings |
| Request 3, labels | "P3" of the layout check of the text is "P2, text". Header labels renamed: in `hub/check_report.py` P1 to P5 (sheet check) became SC1 to SC5, in `tests/planted_errors/test_planted_errors.py` P1 to P9 became PE1 to PE9; the history keeps the old labels (USER) | No "P3" outside the history but the request P3 (one sheet per group of areas) |
| Request 4, records | README status line removed, with pointers for users without Claude, Claude users and maintainers; `CHANGELOG.md` dates v1.0.0 and adds v1.0.1; `docs/design/request_template.md` removed (USER) | |
| Decision 5, defaults | The defaults table in `docs/how_the_hub_works.md`; the guide and the templates link to it (USER) | `tests/unit/test_docs.py`: the table against `hub/spec.py`, with two planted errors |
| Decision 6, thin project | `docs/reporting_rules.md` (rules 1 and 2 added), `docs/claude/analysis_guide.md`, `docs/claude/project_instructions.md` (verbatim, no path differs), `docs/design/README.md`; `docs/design/project_instructions.md` removed; references fixed (USER) | `tests/unit/test_docs.py`: every path named in the current documents exists, with two planted errors |
| Decision 7, records | `docs/maintenance/release_checklist.md`; v1.0.0 notes and checklist moved to `docs/releases/`; the build log of v1.0.0 moved verbatim to `docs/history/`; `RECORDS` and `RECORD_PREFIXES` of `hub/manifest.py` (USER) | `tests/unit/test_docs.py`: `docs/releases/`, `TEST_REPORT.md` and this log outside the manifest |
| Checks of the new checks | `check_wording()` C19 (CROSS-SECTION, COUNT ONE) runs in the tests only, as the rest of `check_wording()` (USER) | |

**The run of every test.** Tested commit `c936d7bbff80aba3109337453697fecaa5fca8ab` (the last change to the toolkit: `KEYS.md` regenerated and equal to v1.0.0 byte for byte, `MANIFEST.sha256` regenerated, 152 files, 0 problems). `python3 tests/run_tests.py all` with the ESS stratum table and a clean working tree, 20 minutes: **19 passed, 0 failed, 0 skipped of 19**. New or changed: `unit/test_docs` 9 of 9, `golden_malmo/test_malmo` 18 of 18, `wording/test_wording` 71 of 71 (5 bases x 10 word sets, 160 texts with 0 findings; every count 1, 40 texts with 0 findings), `planted_errors/test_planted_errors` 46 of 46 (32 caught, the swapped numbers warned, 13 clean controls). Golden: `golden_vt/test_build` 47, `test_engine` 31, `test_sensitivity` 21, `test_results` 32 of 32 (644 glmer values, 0 differ from VT), `readme_run/test_readme` 5, `stress/test_stress` 6, `engine_version/diff_results` 0 changes, `golden_ess/test_programs` 5 of 5, `test_derived` 115 of 115, `test_weighted` 9 of 9. No golden value changed. The fast job of GitHub Actions on `c936d7b` passed (run 45162994639).

**Text against v1.0.0** (a one-off comparison in this chat, the golden VT case run from the tag `v1.0.0` and from `c936d7b`): the full report of the golden VT case differs in one word, "which carries" for "which carry" in the note of Table 3a (1 of the 250 strata, treatment), and the report sheet only in the version of the hub; the data report is identical. The golden Malmö reports differ only by rules a and b: the sentences "All 25 area-tables were reported" and of the anomaly rule left out, "25 of the 25 areas", "the masked strata", the note of Table A without the area-periods, and the rows of the data report. The review prompt's measurement of the text of the sheet (`docs/maintenance/review_prompt.md`, appendix) on the sheets of Malmö, the long table, the microdata, the long table with one quarter and the 50 sheets of the wording test: 0 text blocks beyond their column by more than 0.75 px.

## Requests for later versions

Patch or minor, when Johan decides:
- **H5 and H6 with one period** (build chat 9). With a single period, H5 (incomplete area-periods dropped) and H6 (areas with masking dropped) drop the same areas, so Table SI-3 shows the same analysis twice. Leaving one out changes the rows of the sensitivity analyses in the locked results, so it is not a patch.
- **A faster `setup.sh`** (build chat 9, USER). Install R and lme4 with `--no-install-recommends`, which here took 50 packages in place of 784.

Minor versions or later, decided when the data of the ST project show what is needed (unchanged from v1.0.0, sections in `docs/history/build_log_v1.0.0.md`):
- P1 and P3 to P6, the layout for many areas and strata (section "Step 4 STOP", "The scope of v1.0.0"). P3 is one sheet per group of areas.
- P8, benchmark and strategy, v1.1.0 (section "Build chat 6").
- Whether a category must state its text in running text, now its label in lower case by default (section "Build chat 7").
- The requests named in the questions of the scope of `templates/request_template.md`: reports in Swedish, neutral wording of a direction that is not a judgement, a strategy worded from the benchmark, other presentations of many areas.

## Next step

State (2026-11-23, build chat 9): v1.0.1 is built and tested on `build/v1.0.1`; the target of the release is the records commit that follows `c936d7b` and adds `TEST_REPORT.md`, `docs/releases/v1.0.1_notes.md` and this log. `docs/releases/v1.0.1_checklist.md`, in the head of the branch, names it with the golden run and the SHA-256 of the attachments.

1. **Johan** reads the report of STOP B, starts a review chat with `docs/maintenance/review_prompt.md` and that report, and, if he approves, merges the pull request with a merge commit and creates the release `v1.0.1` on the target, following `docs/releases/v1.0.1_checklist.md`. He reports "release done" in a build chat.
2. **The build chat after the release** (`docs/maintenance/release_checklist.md`, "After the release"):
   1. checks the release with the GitHub API and a fresh clone of the tag, and records the checks in its section of this log;
   2. deletes `claude/00_START_HERE.md`, `claude/HUB_rules.md` and `claude/HUB_request_template.md` from the hub project with the Projects tool, and keeps `claude/HUB_registry.md`;
   3. rewrites `claude/HUB_changelog.md` in the form of the build prompt, under about 40 lines: v1.0.1 in force, the known defects (H5 and H6 with one period), v1.0.0 in one line;
   4. asks Johan to paste `docs/claude/project_instructions.md` of the release into the instructions of the hub project, and checks that the pasted text equals the file. Not before the release, since the text refers to files that v1.0.0 lacks.
3. **Analysis chats** start with the release in force, from the project instructions and `docs/claude/analysis_guide.md` of the clone.
