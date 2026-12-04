# Changelog

All changes to smaihda-hub are listed here, newest first. The version follows semantic versioning: a change of a
reported number or of the format of the locked results file is a major or minor version, a correction that changes
no number is a patch. Each release names the engine it pins. Each version is headed with the date of its tested
commit, the commit that the tests of its release ran on.

## v1.3.0 (2026-11-24)

A minor version: new options of the specification, new fields of the arrays and new keys (`KEYS.md`: `tableA.<o>` with
the cases and the share of each area-period and of the total, the arrays `left_out` and `breaks`, and
`<o>.build.left_out_*`), and new commands; no key renamed or removed, and no golden value changed. Engine: smaihda
v1.10.0, as in v1.0.0. From the analysis and the review of SDB-20261123-wt-primarycare and Johan's request "A review
prompt for analysis chats" (task of 2026-11-24).

- Corrected: the full report of an outcome without masked cells no longer promises the sensitivity analyses H2 to H6 and
  a Table SI-3 that does not exist, nor says that the specification defines none; "Data and strata" says that masked
  units are allocated or dropped only where a handling of them ran; the analysis log names the versions run and those
  not run. The checks `check_references()` (every reference to a table or a figure must have its caption) and
  `check_sensitivity_text()` run on every full report.
- Corrected: references to Figure 3c, Table 3 and Table B where the report does not hold them (level standard, no
  example areas, one period), and the note of Table 6 at level standard.
- Corrected: a false CONTEXT warning for a key whose recorded context begins inside a URL.
- Corrected: a digit in an outcome label, or in any other text of the specification that a report writes, is accepted
  inside that text only (`spec.quoted_texts()`), on the full report and both report sheets; the known defect of
  v1.0.0 to v1.2.0 removed.
- The texts of the specification that the reports quote are checked by the style rules of the reports at locking, and
  warned about by `stage1`, before any estimate.
- `socialstyrelsen_sdb` counts its index columns from the year row (three or four), and both SDB profiles name one
  source for Socialstyrelsen's answer on "X" and "--" (`profile_version: 2`, so that a specification locked with the
  profiles of v1.2.0 stops on a rerun with this release). The stop of the measures names the index columns used and
  counted; the Stata rebuild takes the count of the reader.
- New fields of the specification: `status` (preliminary or final, default final, written by the draft of stage 1 as
  a commented line with its question), `rerun_of` (the delivery a rerun replaces; the package is
  `<ID>_r<n>_package.zip`), `source.breaks` (known breaks in the reporting, reported and never acted on) and
  `exclude_area_periods` (area-periods left out on the user's decision, with reason and source, treated as not
  reported and counted as left out in the reconciliation). Each is stated in the data report, the analysis log, the
  full report and the report sheets in English and Swedish.
- Table A has a second panel, the share of cases by area and period, and the data report a table of the share of cases
  by area and period from the published area totals. With one period, H5 and H6 are shown once.
- The run writes the row of the registry, `<ID>_registry_row.md`, in the package and beside it. `HANDOFF.md` gives the
  placement of the data and a profile file for a rerun, and `python -m hub.check_report` reads no data.
- Review: `docs/maintenance/analysis_review_prompt.md` (version 1.0) for a review of an analysis chat at the STOP of
  stage 1 and after delivery; `python -m hub.compare_results` and `python -m hub.measure_sheet`; `bash setup.sh
  --check`, which installs nothing, and R installed without the recommended packages; review prompt 1.2. The analysis
  guide gives the date of the ID, the files sent for review, reruns, and the template `templates/decisions_template.md`.
- Tests: `tests/matrix/test_matrix.py`, eight runs that cover every pair of values of eight configurations of a
  specification on exports with three index columns, with planted errors; `tests/unit/test_review_tools.py`; new
  checks in the scope, sdb and README tests.

## v1.2.0 (2026-11-24)

A minor version: new capabilities and new keys (`KEYS.md`: `periods.analysis_n`, `periods.analysis_first`,
`periods.analysis_last`, and `<o>.build.outside_grid_*` with `<o>.build.additivity_outside_grid` for an outcome that
declares units outside the stratum grid); no key renamed or removed, and no golden value changed. Engine: smaihda
v1.10.0, as in v1.0.0. From the gaps of the analysis SDB-20261123-wt-primarycare.

- Units outside the stratum grid: an outcome may declare units that the published totals count and no stratum holds,
  such as a sex or an age group outside the published categories (`outcomes[].outside_grid` with meaning, source, n and
  cases; n and cases from the draft of stage 1, required at locking). They are derived where every stratum cell of the
  area-period is visible, with the same rule for each published one-way margin, reconciled (published = analysed +
  masked + outside the grid) and reported by area and period in the data report and the analysis log, and as units
  that belong to no stratum and are not analysed in the full report, Table B, Figure 1 and the report sheets. Without
  the declaration the build stops and names the field, the area-periods and the totals; with it, an area-period with a
  masked cell stops, and so do other totals than the declared ones.
- The reports name the periods of the analysis, not those of the source file: the subtitle and the data line of the
  report sheet (English and Swedish), the captions of Tables 1 and 6 and Figure 1 (the defect of v1.1.0 with a
  specification that uses some of the periods of its source). The data report names both.
- An annual export of Socialstyrelsen's statistical database is read as published: `wide_xlsx` takes a year row with no
  month row (`period_format: year`), and the new profile `socialstyrelsen_sdb_year` reads it; `layout.index_columns` of
  `wide_xlsx` is optional, counted from the year row.
- Generated margins in the wide reader: `margins.generate` in `wide_xlsx`, as in `long_csv`. In both readers an
  area-period with every cell not reported ("--") gets an area total that is not reported (area-wide non-reporting),
  where `long_csv` refused any code before; an area-period partly not reported, or a masked cell, is refused. The stop
  for missing totals (B10) names only what is missing and points to `margins.generate`.
- `run_analysis.py run --decisions <file>` places the decisions taken in the chat below the table of the analysis log,
  with the SHA-256 of the file, before the package and its manifest are built. Without it the log is as before.
- `inspect` with a profile of a wide export, and every reading or build error of `inspect`, `stage1` and `run`, end with
  `STOP: <message>` and exit status 1, not a traceback.
- Tests: `tests/sdb/test_sdb.py` with the synthetic exports of `tests/synthetic/make_sdb.py`; the wording test with two
  bases from the statistical database and the check of the periods (`check_period_range()`); the Swedish test with two
  runs.

## v1.1.0 (2026-11-23)

A minor version: new capabilities; no key added (`KEYS.md` unchanged) and no golden value changed. The locked results
record the source profile in their provenance (`meta.profile`), a field of `meta`, not a key. Engine: smaihda v1.10.0,
as in v1.0.0.

- A report sheet in Swedish: `report_language: sv`, with the Swedish words of the specification in an `sv` block beside
  each word, the fixed phrases and the glossary of `hub/sv.py`, Swedish numbers (16,5 %, 2 665 119) and dates; the
  package holds the English sheet beside the Swedish one, and both are checked. The full report stays in English.
- Source profiles by path: `source.profile` names a profile of `profiles/` or gives the path of a profile file, validated
  against the schema of `hub/profile.py`, locked with its SHA-256, recorded in the provenance and copied into the package.
  The long-table reader and `inspect` read Excel as well as CSV (sheet, header row).
- The section "Checks" of the full report counts the periods of the analysis, and names those of the source where they
  differ (the known defect of v1.0.1).
- A classification threshold other than the overall share is refused at locking with its question.
- The refusals, warnings and documents describe the scope as that of the hub, not of v1.0.0.
- A new request template (templates/request_template.md, replaced by the Word template in v1.4.0), a user guide (`docs/user_guide.md`), a first screen of the
  README for users, and `docs/maintenance/README.md` for maintainers.
- A tidy repository: each golden case in `tests/golden/<case>/` with its inputs, references, specification and README;
  the synthetic data in `tests/synthetic/data/`; `compare_re()` in `hub/third_party/`; the folders data and third_party
  removed from the top level; unused programs of the ESS supplement removed.
- Tests: `tests/swedish/test_swedish.py`, `tests/profiles/test_profiles.py`; the wording test checks the period count;
  the unit tests check the refusals, the Swedish glossary, the versions named in the documents and the top level.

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
