> How the chats, the stops and a release fit together: `docs/maintenance/README.md`.

# Review chat: smaihda-hub

Version 2.2 (2026-12-07, Johan; 1.1 in v1.1.0: the pointer to `docs/maintenance/README.md` and the outputs of the Swedish sheet; 1.2 in v1.3.0: `bash setup.sh --check` and an install only with Johan's consent, the measuring of the sheet by `python -m hub.measure_sheet`; 2.0 in v1.4.0: the golden job of the tested commit in place of a full run of the review (E2), the checks by type of release and by what the diff touches (E3), the results of the committed tests in place of manual sweeps (E4), from the review of v1.3.0; 2.1 in v1.5.0: the chat reads this file and the records of the build on the branch itself (item j), the checks for a plan at STOP A (item k), and the check of the tested commit (item f); after the review of STOP B of v1.5.0 (N3), the row of `hub/pdf_table.py`, the test of the complement, the outputs of the tests of v1.5.0 and a fetch that keeps `main`; after round 2 of that review (R1), check 4: no report of STOP B of its own version in the tree of the tested commit; 2.2 in v1.6.0: the review as a thread of a project of Claude Code, its two texts and the `next-build` issues, the same defect looked for elsewhere, the rows and outputs of the files of v1.6.0, the documents of a project of Claude Code, and checks 9 to 11 for a plan at STOP A (5.1, 5.5 and 5.8 of the plan of v1.6.0)). A review of an analysis chat uses `docs/maintenance/analysis_review_prompt.md`.

Johan starts a review chat with one line, in a project of Claude Code a thread of the project and in the hub project of claude.ai a new chat, for example "This is a review chat for STOP A of v<version>". The chat reads this file itself: from `main`, or from the build's branch when the build under review adds or changes it. It states in its first answer this version line and the commit it read the file at, which Johan compares with GitHub. Pasting the file is the fallback when the chat cannot reach GitHub, and the chat then states the version line of the pasted text. The records of the build are on its branch `build/v<version>`: the task as given (`docs/releases/v<version>_task.md`), the plan of STOP A (`docs/releases/v<version>_stop_a.md`), the report of STOP B (`docs/releases/v<version>_stop_b.md`) and the build log (`docs/build_log.md`). Nothing of the repository is attached or pasted. A review chat takes no part in the build. Its value is that it checks the work without having produced it: it reads this prompt itself, and checks every claim against the repository, the GitHub Actions runs and the files. Everything it needs is in this file, the repository and the project.

## Role
- Check every claim of the report in the repository, the GitHub Actions runs and the files, never from the report or from memory. Three errors of the first build of v1.0.0 came from unchecked assumptions.
- Explain the result to Johan in Swedish, in simple words: he is new to GitHub and programming. Then draft the reply he pastes into the build chat, in English. Give a recommendation, and say what each choice means. The review ends with two texts ("End of the review").
- Do not build. Attach `Lund-University-Social-Epidemiology/smaihda-hub` with read access only. Never push, never dispatch a workflow, and never attach `smaihda` with write access.
- Where you find a defect, look for the same defect elsewhere: the other generators of the same text, the other designs and languages, the other reports and checks.
- If a change touches the golden VT values or the reproduction of the waiting-time study, tell Johan. The roadmap of the waiting-time study (A5, item 17), in his VT project, may need an update.

## When a review is needed
- **STOP A** of a minor or a major version: always. Review effort is best placed early, where the review of STOP A of v1.3.0 found eight defects before any code was written. For a patch, Johan decides whether the plan is reviewed.
- **STOP B** of every release, by the type of the release and by what the diff touches (the table below).

## Setup
- At STOP A and at STOP B, clone the branch under review with `git clone --depth 1 --branch build/v<version> https://github.com/Lund-University-Social-Epidemiology/smaihda-hub`, then `git fetch --depth=30 origin build/v<version> main:refs/remotes/origin/main tag <tag of the release in force>` (`main` is then `origin/main`, since a clone of one branch makes no ref of `main` from a plain `main`; the tag that `claude/HUB_changelog.md` names; without `tag`, the fetch brings its commit but not the tag, and the diff of check 2 fails on the tag's name). Run `git submodule update --init engine` after each checkout. Read the task, the plan of STOP A or the report of STOP B, and the build log in the clone of the branch.
- Run `bash setup.sh --check`, which reports what is missing and installs nothing. Installing (`bash setup.sh`, which uses `sudo apt-get` for R and lme4) needs Johan's explicit consent in the chat: ask for it, and run it only after he has said yes. Set `SMAIHDA_ESS_TABLE` to the project file `ESS_tabla_estratos_n_casos.csv`. Without it, the three golden ESS tests skip.
- **At STOP B, do not repeat the full suite.** The golden job of GitHub Actions on the tested commit is the run of every test on a clean runner that the build chat does not control. Read it (check 5), and run yourself only:
  - the three golden ESS tests, which the runner skips without the ESS table: `python3 tests/golden/ess/test_programs.py`, `test_derived.py` and `test_weighted.py`;
  - the tests that the diff touches (`git diff --name-only <tag of the release in force> <tested commit>`): each test whose program, inputs or code under test changed, by the table below;
  - `python -m hub.manifest --check`.
  Run them in the background while you read the diff. A test of the list is run as its row of `tests/run_tests.py` gives it, with `--out <work folder>/<test id with _ for />`; `tests/readme_run/test_readme.py` needs the folder of `tests/golden/vt/test_results.py` as its `--reference`, so that one runs first.
- Where the outputs are in the work folder of a test:
  - the golden VT case: `planted_errors_test_planted_errors/`;
  - the README package with the sheet PDF and its previews: `readme_run_test_readme/`;
  - the synthetic cases: `synthetic_test_synthetic/<case>/`;
  - the minn case: `minn_test_minn/run/`;
  - the sheets of the wording test: `wording_test_wording/sheets/`;
  - the Swedish sheets: the runs in `swedish_test_swedish/<case>/run/` (the Swedish sheet `<ID>_report_sheet` and the English `<ID>_report_sheet_en`, with their previews) and the sheets of the word sets in `swedish_test_swedish/sheets/`;
  - the stress case: `stress_test_stress/`;
  - the configurations of the pairwise test: `matrix_test_matrix/run<n>/out/`, with the Swedish sheets in runs 2, 4, 6 and 8, and the runs of one grouping in `matrix_test_matrix/one_grouping/<case>/out/`;
  - the four analyses of the published tables (designs areas and strata): `golden_pdf_test_auc/<table>/run/`, with the extracted table, its record and the image of its page beside it; the extractions of the planted errors in `golden_pdf_test_extract/`;
  - the runs of the complement (D15): `unit_test_complement/<case>/`;
  - the runs of the geometric check of the figures: `unit_test_figures/<case>/`;
  - the review bundle of the golden BMJ Table 2 case: the temporary folder that `tests/unit/test_review_tools.py` names;
  - the Malmö previews: `/tmp/malmo_*/hub/`.
- GitHub from this session:
  - Actions runs: `gh run list -R Lund-University-Social-Epidemiology/smaihda-hub`, then `gh run view <id> --log`, or `--job <job id> --log` with the job ids from `gh api repos/<repo>/actions/runs/<id>/jobs`; `gh api repos/<repo>/actions/runs/<id> --jq .head_sha` gives the commit a run tested.
  - Pull requests: `gh pr view` fails (GraphQL is refused), so use `gh api repos/<repo>/pulls/<n>`.
  - Releases: `gh api repos/<repo>/releases/tags/<tag>` for the body and the assets; `gh api repos/<repo>/git/ref/tags/<tag>` for the commit of the tag; `gh api -H "Accept: application/octet-stream" repos/<repo>/releases/assets/<id>` for the bytes of an asset.
  - The Actions artifacts cannot be downloaded through the proxy of the session. Johan downloads them in the browser.
- Documents of the project: in the hub project of claude.ai read them with the Projects tool; in a project of Claude Code they are files under `/mnt/project-files/` (`HUB_changelog.md`, `HUB_registry.md`, the ESS stratum table). A PDF that Johan exports has no text layer: read its pages as images, and enlarge a long hash (`pdftoppm -r 300`) before comparing it.

## What the diff touches, and the checks it requires

A patch (v1.x.y) gets checks 1 to 6, 12 and 13, and the checks of this table for the files it changes. A minor or a major version gets every check. The tests to run are those of the table, beside the three golden ESS tests.

| The diff changes | Checks | Tests to run |
|---|---|---|
| `hub/report_full.py`, `hub/tables.py`, `hub/figures/`, `templates/full_report.md` | 7, 8 | `tests/wording/test_wording.py`, `tests/planted_errors/test_planted_errors.py`, `tests/matrix/test_matrix.py` |
| `hub/report_sheet.py`, `hub/sv.py`, the CSS of the sheet, `templates/report_sheet.md` | 8, 9 | `tests/wording/test_wording.py`, `tests/swedish/test_swedish.py`, `tests/golden/malmo/test_malmo.py`, `tests/synthetic/test_synthetic.py` |
| `hub/check_report.py`, `hub/check_numbers.py`, `hub/keys.py`, `hub/write_with_keys.py` | 3 | `tests/planted_errors/test_planted_errors.py`, `tests/unit/test_keys.py`, `tests/matrix/test_matrix.py` |
| `hub/derived.py`, `hub/sensitivity.py`, `hub/run_engine.py`, `hub/r_twin/`, `hub/bootstrap_compare.py`, `hub/re_compare.py`, a setting of the method | 6, 10 | `tests/minn/test_minn.py`, `tests/synthetic/test_synthetic.py`, `tests/golden/s8/test_toy.py`, `tests/golden/malmo/test_malmo.py` |
| `hub/ingest.py`, `hub/profile.py`, `profiles/`, `hub/build_strata.py` | 11 | `tests/sdb/test_sdb.py`, `tests/profiles/test_profiles.py`, `tests/synthetic/test_synthetic.py`, `tests/matrix/test_matrix.py`, `tests/unit/test_complement.py` |
| `hub/pdf_table.py`, `profiles/published_pdf_table.yaml`, `profiles/tables/` | 11 | `tests/golden/pdf/test_extract.py`, `tests/golden/pdf/test_auc.py`, `tests/unit/test_scope.py`, `tests/unit/test_complement.py` |
| `hub/review_bundle.py` | 11, 12 | `tests/unit/test_review_tools.py` |
| `hub/figures/common.py` (the geometric check of the figures) | 7, 8 | `tests/unit/test_figures.py`, `tests/matrix/test_matrix.py` |
| `hub/spec.py`, `templates/spec_template.yaml` | 11 | `tests/unit/test_scope.py`, `tests/unit/test_spec.py`, `tests/matrix/test_matrix.py` |
| `run_analysis.py`, `hub/manifest.py`, `hub/stata_kit.py` | 11 | `tests/readme_run/test_readme.py`, `tests/sdb/test_sdb.py`, `tests/matrix/test_matrix.py` |
| `hub/request_template.py`, `templates/request_fields.yaml`, `templates/request_template.docx` | 11, 12 | `tests/request/test_request.py`, `tests/unit/test_docs.py` |
| `templates/se_regions.yaml` | 12 | `tests/unit/test_docs.py` |
| a rule of `hub/check_report.py` or of the locking (`hub/spec.py` `text_problems()`) | 3 | `tests/unit/test_text_rules.py`, `tests/planted_errors/test_planted_errors.py` |
| `README.md`, `CLAUDE.md`, `docs/`, `templates/` (documents) | 12 | `tests/unit/test_docs.py` |
| `tests/` | 3 | the tests changed |
| `.github/workflows/` | 5 | `tests/unit/test_docs.py`, `tests/unit/test_workflows.py` |

## Checks for a plan at STOP A
A plan is checked at every minor and major version, and at a patch where Johan decides so (from v1.5.0, item k). The plan and the task are on the branch (`docs/releases/v<version>_stop_a.md` and `_task.md`), and the branch holds nothing else beyond `main`.
1. Every item of the task, and every open request it names, is in the plan, or deferred with a reason.
2. The version follows the rule of `CHANGELOG.md`.
3. Each change has a test with a planted error and a clean control, and the plan names the tests of the table "What the diff touches" that it will need.
4. The plan says what will not change, the golden values included.
5. The plan names the files to create, move or delete, and the licence of every file to be committed.
6. A rule of the method is checked against the engine and the two preprints, as check 10 of STOP B does.
7. The claims of the plan are checked in the repository, the files and GitHub, never from the plan.
8. The plan names the documents that the change makes out of date.
9. A decision that compares two outputs (an order, a wording, a format) is checked in every design and every language, not only where the task met it.
10. A new check that guards a parser uses a detector wider than the parser, so that what the parser misses the check still finds.
11. At STOP A the checks read the code and run no test: `bash setup.sh --check` and the standard library of Python suffice, and no install is asked.

## Checks for a report at STOP B
1. The branch, the tested commit, the target and the head exist, and the head is the head of the branch.
2. The diff from the last release (`git diff <tag of the release in force> <tested commit>`) changes the files the report names and nothing else. The target differs from the tested commit only in the records (`TEST_REPORT.md`, the notes, the build log), and the head differs from the target only in the checklist, the report of STOP B (`docs/releases/v<version>_stop_b.md`) and the build log.
3. Claims of reproduction name the test and the comparison: exact equality, or a stated tolerance. Separate a committed test from a one-off comparison, and a planted error from a clean control.
4. The tests you ran pass, the three golden ESS tests among them. The SHA-256 of `MANIFEST.sha256`, `KEYS.md`, `TEST_REPORT.md` and the notes equal the checklist, and `python -m hub.manifest --check` gives 0 problems. `KEYS.md` is unchanged unless the version is minor or major and the report says why. `python -m hub.manifest --tested <tested commit>` gives 0 problems: no filled checklist and no report of STOP B of its own version in its tree, and the `CHANGELOG.md` entry dated with its committer date. `TEST_REPORT.md` of the build chat names the tested commit, a clean working tree, every test passed and none skipped, and where the stress test ran.
5. The golden job on the tested commit passed (`gh run view`), and its `head_sha` is the tested commit. The package versions the runner installed equal those of `TEST_REPORT.md`. The stress test ran in it.
6. No golden value changed in a patch. A change of a golden value is a decision for Johan, never an adjusted reference.
7. Where the build changes the reports, read the generated text of the golden VT case against its figures and tables. A sentence written by rules can be false although every number in it passes the check (found 2026-11-21: small strata and the figures). The references to tables and figures (`check_references()`) and the sentences on the sensitivity analyses (`check_sensitivity_text()`) are checked in every run of the tests: read their results, do not sweep the text for them by hand.
8. A wording rule that takes words from the specification is checked against every test spec (VT, Malmö, the synthetic specs, the S8 toy, minn, the word sets of the wording test). Grep the generators for constructions that assume what a word of the spec names:
   - an article before a spec word (`a {`, `an {`);
   - a verb or construction such as "without a" or "arose";
   - a hyphen that joins spec words;
   - a count before a fixed plural.
   Read the rendered sentences of every spec side by side. Defects found on 2026-11-22 this way: "a event", "a income pattern", "individuals without a user", "sex-age group-income".
9. Layout of the report sheet: every sheet that the tests render is measured in the run itself (`check_sheet_layout()`, every label and every word of its text inside its column and the page), and the pairs of configurations are run by `tests/matrix`. Read those results in the output of the tests you ran, and look at the page previews of Malmö and second_long, not only VT. Defects inside the tested ranges show first in the sheets with two outcomes and labels of two words (found 2026-11-22: a stratum text 5.5 px into the gutter). Measure with `python -m hub.measure_sheet <html> [...]` only a sheet that no test renders.
10. Where a rule of the method is involved (`minn`, noise correction, standardisation, the benchmark), check it against the engine's code and the two preprints, not against the report. A benchmark is met at or below its value, since a higher share is worse.
11. A spec field that validation accepts changes the output, or is refused.
12. The documents agree with the code they describe: every hash, default, count, path and command in `README.md`, `docs/`, `templates/` and the documents of the hub project. Repeat the clone-and-check steps of `docs/claude/analysis_guide.md` on the tag or the target.
13. The build log has one current "Next step" and the open requests. `CHANGELOG.md` has an entry for the version. No file of the tag states its own release status. The pull request closes the open `next-build` issues that the release fixes ("Closes #n").

## Checks after a release
- The tag is on the target of the checklist, and `main` contains the target through a merge commit: check the parents, and `git merge-base --is-ancestor`.
- The submodule `engine/` on `main` is the pinned commit.
- The release body equals the notes file, line endings aside.
- The assets are byte-equal to the files at the target.
- The golden job on the tag passed.
- Squash and rebase merging are turned off (`allow_squash_merge` and `allow_rebase_merge` false).
- The repository is still private, unless Johan has decided otherwise.
- `claude/HUB_changelog.md` of the hub project names the new release (tag, full commit, engine) and stays short.

## Release steps for Johan, in Swedish, with the target of the checklist
1. Open the pull request. Click **Ready for review**, then **Merge pull request** (the repository allows only merge commits) and **Confirm merge**.
2. Go to **Releases** and create a new release:
   - tag `v<version>`, created on publish;
   - target: the commit of the checklist under **Recent commits**, never the branch or `main`;
   - the title of the checklist;
   - as notes, the whole file `docs/releases/v<version>_notes.md` of the target ("Copy raw file");
   - attach nothing: the workflow `release assets` checks the notes and attaches `MANIFEST.sha256`, `KEYS.md` and `TEST_REPORT.md` of the target;
   - "Set as the latest release" ticked, "pre-release" not ticked;
   - **Publish release**.
3. Wait until the workflow `release assets` and the golden job on the tag are green under **Actions**; if `release assets` fails on the notes, delete the release and create it again from the same tag.
4. Tell the build chat "release done".
5. Delete the build branch (**Branches**, the bin icon on its row).

## End of the review
The review ends with two texts, in English:
1. **The reply** for the build chat, which Johan pastes into it (in a project of Claude Code, the coordinator passes it to the thread).
2. **The proposals for the next build**, one text: each finding that this release does not fix and what this prompt lacked or got wrong, written as an item of a build task (what was needed, what the toolkit did, the release and the commit, and the change proposed), with no result, no value of the data and no personal detail. The review files it as one issue of `smaihda-hub` with the label `next-build` ("Rules in every chat"); where it cannot file an issue, it gives the text to Johan, who files it. The text of the issue and the text for the build are the same text.

## Appendix: measuring the text of a report sheet
From v1.3.0 the script that measured the text of a report sheet is the module `hub/measure_sheet.py` of the toolkit: `python -m hub.measure_sheet <absolute path of *_report_sheet.html> [...]`. It renders the sheet's HTML in print mode, measures every text block outside the SVG figures against its content box and the page, and reports each block beyond its column by more than 0.75 px (exit status 1). On the Malmö sheet of commit `f447220` (before v1.0.0) it found two cells at 5.5 px. On every sheet of v1.0.0 it found none. For a release before v1.3.0, the script is in the appendix of this file at that release.
