# Changelog

All changes to smaihda-hub are listed here, newest first. The version follows semantic versioning: a change of a
reported number or of the format of the locked results file is a major or minor version, a correction that changes
no number is a patch. Each release names the engine it pins. Each version is headed with the date of its tested
commit, the commit that the tests of its release ran on.

## v1.0.1 (2026-11-23)

A patch: no reported number, key or format of the locked results file changes, and `KEYS.md` is unchanged. Engine:
smaihda v1.10.0, as in v1.0.0.

- With a single period (a cross-section), the reports leave out the sentences on the area-periods and the anomaly
  rule, and count masked cells and additivity in areas and strata; the H5 label of such a spec names the areas.
- A count of one takes the singular before every fixed plural of the generated texts.
- The layout check of the text of the report sheet is labelled "P2, text" (it was "P3", the label of a request not built).
- `docs/reporting_rules.md`, `docs/claude/analysis_guide.md` and `docs/claude/project_instructions.md`: the rules of the
  reports and how an analysis chat works, moved from the hub project into the repository.
- The defaults of the specification are listed in `docs/how_the_hub_works.md` and tested against `hub/spec.py`.
- `docs/maintenance/` (build prompt, review prompt, release checklist), `docs/releases/` (notes and checklist of each
  release, outside the manifest) and `docs/history/` (the build log of v1.0.0); `docs/design/` is the design history of
  v1.0.0.
- Tests: `tests/unit/test_docs.py` (defaults, records, paths of the documents); the wording test renders every count set to 1
  and a single period with masked cells; the golden Malmö test checks the cross-section wording.

## v1.0.0 (2026-11-22)

First release. Engine: smaihda v1.10.0, commit `1ec2dc474f74bae9e6f8060f2b075ee85328a6a8`, doi:10.5281/zenodo.24404839,
pinned as the submodule `engine/`.

- `run_analysis.py` with `inspect`, `stage1` and `run`: from a source file and a locked specification to a package with
  the locked results, the full report, the report sheet, the keys files, the analysis log and `MANIFEST.sha256`.
- Source profiles `socialstyrelsen_sdb`, `long_table`, `stratum_table` and `microdata_csv` (with optional survey weights).
- The measures of the S-MAIHDA preprint and of the ESS preprint (version 2): the engine in Python and R (agreement to
  8 decimals), the derived quantities of SI-B, the sensitivity analyses of masked cells and weights, and at level
  publication the bootstrap comparison, the random-effects comparison and a Stata validation kit.
- Strata below `settings.minn` by the rule of the engine: left out of the measures that give every stratum the same
  weight, kept in those that count individuals, stated in the full report and marked in the figures; `settings.minn: 1`
  puts every stratum in every measure.
- An optional benchmark (target) per outcome, validated at locking, compared in the full report with the overall share,
  the areas and the strata, and drawn on the report sheet.
- The key system (`{key|spec}`), the key catalogue (`KEYS.md`), and three checks of every report against the locked
  results: the full report, the report sheet (with the layout of its labels and of every line of its text) and the figures.
- Tests: golden cases (the waiting-time study, the ESS application, the Malmö table, the S8 toy spreadsheet), the
  engine version test (v1.9.0 against v1.10.0), synthetic data of known and of a second structure, a hand-computed case
  with strata below minn, a stress case beyond the tested ranges, the wording of the generated texts with the words of
  every spec of the tests, planted errors, and the run of the README commands without Claude (`tests/run_tests.sh`,
  GitHub Actions).
- Sentences written by rule from the words of the specification (unit, case words, area, period, dimensions,
  category texts) with no article, verb or construction that depends on what a word names.
- Templates of the specification, the request, the analysis log, the reports and `HANDOFF.md`.

Built from the analysis package of the waiting-time study (VT package v1.9.1) and the package of the ESS application;
the build is recorded in `docs/history/build_log_v1.0.0.md`.
