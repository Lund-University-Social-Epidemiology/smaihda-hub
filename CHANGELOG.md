# Changelog

All changes to smaihda-hub are listed here, newest first. The version follows semantic versioning: a change of a
reported number or of the format of the locked results file is a major or minor version, a correction that changes
no number is a patch. Each release names the engine it pins. Each version is headed with the date of its tested
commit, the commit that the tests of its release ran on.

## v1.6.0 (2026-12-07)

A minor version: a new field of the specification (`outcomes[].denominator_definition`, V29), a new field of the
request form (version 4), approved table profiles of published PDFs, new refusals at locking that name their questions
(V28, C34 to C36 at locking), and the review bundle; no key renamed or removed, and no golden value changed. Engine:
smaihda v1.10.0, as in v1.0.0, with no change. From the task of v1.6.0 (2026-12-07): the proposals of the analyses and
reviews of 2026-12-07 and issue #9 with its two comments, with decisions D1 to D23 of the plan.

- Changed (package 0, D20): the workflow `tests` runs the fast job on a pull request and a push to `main` only, and
  the golden job on a tag or a dispatch; a push to a build branch starts no run. A build tests each package in its own
  session with the ESS stratum table, and the golden job runs on GitHub on the tested commit and the tag.
- Fixed (package 1): a period written with an en dash (2011–2013) is accepted in keys and refused nowhere, and a
  period with a space, a full stop or a slash is refused at locking with its question (V28); a text in braces left
  after rendering fails (C34); two full stops side by side fail in the reports and are refused at locking (C35), and
  the reports add a full stop to a quoted text only where it lacks one; in a design with one grouping the terms of the
  other level are refused in the quoted texts at locking, citations set aside (D21); a printed percentage at an exact
  tie passes check (1) of `hub/pdf_table.py` by either rounding, and the record says which (D22).
  `tests/unit/test_text_rules.py` holds a row for each rule of `hub/check_report.py`.
- Fixed (package 2): a count of zero in the clauses of the benchmark is written "none" (in Swedish "inte i någon av"),
  and a possessive follows its count (C36); the data report gives the smallest stratum or area with the word of the
  unit and no empty title or footer; a source read from a published PDF is dated "downloaded" ("hämtad").
- Fixed (package 3): Figure 1 lays out its boxes by their content, with every line inside its box and one arrowhead at
  each box; the label of the overall share of Figure 3a stands on an opaque ground; the rows of a panel of the report
  sheet are a line of their labels apart, and the band labels alternate between two lines where they would touch;
  Figure 3a of one grouping puts the lowest share at the top (D7). Figures 1 and 3a measure their own geometry (C37),
  and check 7 of the sheet fails two labels that overlap (C38).
- New (package 4): the request form, version 4, locks every content control against deletion, says that each answer
  is written inside its grey field, and where a field was deleted all the same quotes the text left in its cell for the
  requester to confirm; the help of the fields of a published PDF names what the request needs, and four fields of
  Appendix B say that they apply in design two_level only. `outcomes[].denominator_definition`, the denominator in
  words, which the full report writes in the definition of the outcome (F29). Approved table profiles in
  `profiles/tables/`, named by their name, each with the SHA-256 of its PDF, on which the extraction stops on another
  PDF. `templates/se_regions.yaml`, the 21 Swedish regions with their county codes and letters.
  `python -m hub.review_bundle` gathers the files of a review with a `MANIFEST.sha256`.
- Changed (package 5): a project of Claude Code is the recommended environment and a project of claude.ai the
  alternative; a review runs as a thread of the project that took no part in the work, and ends with two texts, the
  reply and the proposals for the next build, filed as a `next-build` issue, which the build prompt reads and the pull
  request of the release closes; a package reaches the requester's folder through `/mnt/project-files/` only in
  transit, on the requester's yes. The analysis guide has a version line (1.0); the analysis review prompt is 1.3, the
  review prompt 2.2 and the build prompt 4.2.
- Note: a specification locked with v1.5.0 that holds a period or a quoted text that v1.6.0 refuses (V28, C34 to C36,
  the terms of one grouping) is refused when it is locked again, with its question.

## v1.5.0 (2026-12-07)

A minor version: new options of the specification (`design`, `source.pdf_table`, `outcomes[].case_from`), a new
source profile (`published_pdf_table`), new keys (`build.pdf_rows`, `build.pdf_shares_pass`, `build.pdf_total_pass`)
and the column Designs of `KEYS.md`; no key renamed or removed, and no golden value changed. Engine: smaihda v1.10.0,
as in v1.0.0, with no change. From the task of v1.5.0 (2026-12-06), with decision D15 of the same day, and items 11
and 12 of the review of STOP B of v1.4.0.

- New: designs with one grouping, `design: areas` (the areas alone) and `design: strata` (the sociodemographic strata
  alone), for a source that reports one grouping and not the strata by area; `two_level`, the default, is unchanged.
  The engine runs with no change on the groups as its cells: in design strata the strata have one internal area, in
  design areas each area is one cell. The reports answer Questions 1, 3, 5 and 6 of the ESS preprint for the groups.
  Questions 2 and 4, which need the strata by area, read "Not applicable: the source does not report the strata by
  area." (on a Swedish sheet "Ej tillämplig: källan redovisar inte strata uppdelade på områden."), never a value. The
  keys of each design are in the column Designs of `KEYS.md`. A key of Questions 2 and 4, of the level held at one
  value or of the decomposition is not written in a design with one grouping, and `hub/build_results.py` and
  `hub/check_report.py` refuse it (R21, C30). The full report (`ReportOne`), its tables and figures (Figures 1, 3a and
  S9) and the report sheet, with one panel per outcome in English and Swedish, are written by design, and C32 refuses
  a sentence about the level held at one value or the decomposition. The specification refuses a field that does not
  apply in its design, among them the sensitivity analyses of masked cells that do not apply (V25). The layout is
  tested for 4 to 36 groups and 1 to 3 outcomes; outside these a warning asks how the sheet should present the groups.
- New: a table of a published article or report read from its PDF (`python -m hub.pdf_table`, `pdftotext -layout` of
  poppler) with a table profile beside the specification (`source.pdf_table`, V26; profile `published_pdf_table`).
  The extraction stops unless every share n/N reproduces its printed percentage and the rows sum to the printed total.
  The CSV is written from the parsed values only, a second reading gives the same bytes, the SHA-256 of the PDF and of
  the table profile are in the lock, and the data report shows the image of the page beside the extracted table.
- New (D15): the analysed case as the complement of the published count (`outcomes[].case_from: complement`), for
  every source profile. Where the source publishes only the favourable count, the hub forms the unfavourable case as
  the denominator minus the published count, row by row from the numbers read, before the totals are reconciled and
  before the handlings of masked cells. A masked count gives a masked complement, and a count larger than its
  denominator stops the run. The data report shows per row the published count, the denominator and the analysed case,
  and the full report says once, in the definition of the outcome, that the analysed case is the complement of the
  published indicator. `higher_is_worse: true` is still required (V2); its message and the help of "Is a higher
  proportion worse?" in the request name the complement.
- New: the request, form version 3, with the design and the published table; a form of an earlier version is read
  with design `two_level`.
- New (items 11 and 12 of the review of STOP B of v1.4.0): `python -m hub.manifest --tested <commit>` checks that the
  tree of a tested commit holds no filled checklist and no report of STOP B of its own version and that the entry of
  `CHANGELOG.md` carries the committer date of the tested commit. The release checklist and the build prompt say that
  a tested commit made again after a review updates that date, starts from the head of the earlier round and leaves
  out its checklist and its report of STOP B (round 2 of the review of STOP B of v1.5.0).
- Corrected (C31, a defect of v1.1.0 to v1.4.0): the check of the report sheet compared the numbers of a date as text,
  so that every extract date with a day from 1 to 9 failed it. The run stopped. No delivered number was affected.
- Corrected (C33): the check of the references of the full report read a table of an article named in a quoted text
  of the specification ("Table 2" of the source) as a reference to a table of the report. The run stopped. No
  delivered number was affected.
- Changed: a chat reads its prompt itself from the repository and states its version line, with pasting as the
  fallback; the task, the plan of STOP A and the report of STOP B of a build are committed on its branch, outside
  `MANIFEST.sha256`; the checks of a plan at STOP A.
- Documentation: the diagram "How the parts fit together" (`docs/figures/hub_overview.svg`) in the README and
  `docs/maintenance/README.md`, the table "When something goes wrong" of the maintenance guide, the glossary "Words
  used here" of the user guide, and two corrections of the user guide (the Swedish words are written by the analysis
  chat, and section 2 of the request chooses the mode).
- Maintenance: build prompt 4.1, review prompt 2.1 and analysis review prompt 1.2.

## v1.4.0 (2026-12-06)

A minor version: new options of the specification (`mode`, `rules`, `rules_applied`, `units.person`,
`source.publisher`, `source.documents`, `source.unreported_expected`, `settings.anomaly_share`, `period: all` in
`exclude_area_periods`), new keys (`build.margins`, `<o>.build.anomaly_share_flags`, `<o>.build.level_shifts`,
`<o>.build.level_shift_flags`, `<o>.build.left_out_areas`), a request template in Word and a workflow that attaches
the records of a release; no key renamed or removed, and no golden value changed. Engine: smaihda v1.10.0, as in
v1.0.0. From the review of v1.3.0 and the task of v1.4.0 (2026-12-04).

- Corrected (B3, a known defect of v1.2.0 and v1.3.0): where the hub built the totals (`margins.generate`, or the
  microdata reader), the data report and Table B of the full report called them published, and the reconciliation of
  them tested nothing. The readers record the origin of the totals (`build.margins`); the reports say that the hub
  built them, also for the left-out units, the units outside the grid and the rule on the share of cases, and
  `check_margin_words()` refuses "published" for them in the data report and the full report, also before the area
  word of the specification ("published region totals"). The measures of an analysis cannot have been affected: they
  come from the strata.
- Corrected (B4, a known defect of v1.3.0): masked cells in an area-period with units outside the stratum grid no longer
  stop where every one-way margin of the area-period is published and the margins of each dimension add up, so that
  the two can be told apart; otherwise the stop names the condition.
- Corrected (B6, a known defect of v1.3.0): an area is left out as a whole with `period: all` (or an entry for each
  period, also with one period); it leaves the stratum tables and the engine, at least two areas must remain, and an
  example area cannot be left out as a whole. The reports name the area once.
- Corrected: with `settings.minn: 1`, the note of Table 6 and two sentences on the figures wrote a plural after the
  count one.
- New: the request template in Word (`templates/request_template.docx`), in English, built from Johan's form and
  generated deterministically from `templates/request_fields.yaml`: each text answer in a content control whose tag is
  its key, each choice a group of check boxes tagged `<field>=<value>`, read by `python -m hub.request_template parse`,
  which names the field of every error (two boxes in a group of one choice, none in a required group, "Other:" without
  its text). The Markdown template is removed. The form asks for no word forms, status or totals: the analysis chat
  writes the words of the reports in English and Swedish, and the data report lists them ("Words of the reports").
  The sensitivity analyses of masked cells are one check box each, H2 to H6, with what each answers.
- Changed: the code forms no plural. The unit, the area, the period and each case give the singular and the plural
  (the unit, the case and the period may be left out as a whole); a missing plural, and an English plural formed with
  an s that the word does not take ("countys", "censuss"), are refused with their question, and `period.plural` has
  no default beside a label. A specification of an earlier release that gives a word without its plural is refused.
  The words of the unit, the area, the group and the period are quoted texts: a number word in them stops the
  locking, and a digit is refused.
- New: the mode of the analysis chat (`mode`: exceptions or steps; a specification without it keeps the flow of
  v1.3.0), the rules of the request for the cases that only the data show (`rules`), and each rule applied with its
  case (`rules_applied`), recorded in the analysis log and in "Data and strata" (`check_rules_applied()`). In mode
  exceptions the run refuses a specification without `status` or `units.person`; in mode steps the rules are logged
  as not applied. The registry row has the columns Mode and Review.
- New: `units.person` (default true): where the unit is not a person, the Methods and the data line of each report
  sheet say that the counts are not of persons (`check_person_sentence()`); stage 1 asks it.
- New: `source.documents` (the files that describe the data, listed with SHA-256 and packaged where their licence
  allows) and `source.unreported_expected` (the area-periods of the file of missing reporting, compared with the cells
  coded as not reported; a difference stops stage 1).
- New: an anomaly rule on the share of cases (`settings.anomaly_share`, 3 standard errors and 5 percentage points),
  which compares each area-period with the national share of the same period, as the rule of the counts does, so
  that a change common to all areas is not flagged, and the level shifts of that difference at a known break,
  reported and never acted on.
- New: `inspect` reads a wide export of the statistical database with no specification. Question 2 of the report
  sheet names its stratum after "largest for" ("largest for women aged 0–17"), and keeps "in the stratum (...)" where
  the words of a stratum begin with a preposition.
- New: the column Source of the registry row begins with the publisher (`source.publisher`, or that of the profile).
- New: `CLAUDE.md` with the rules of every chat, the same text as the project instructions;
  `docs/claude/setup_claude_code.md`; the roles of requester and maintainer in the documents; the analysis review
  prompt 1.1 (one review of the specification and the package in mode exceptions, before delivery).
- New: the workflow `release assets`, started only by a published release, checks the notes of the release and
  attaches `MANIFEST.sha256`, `KEYS.md` and `TEST_REPORT.md` of the tagged commit.
- Maintenance: build prompt 4.0 and review prompt 2.0 (packages, the golden job on the tested commit, the stress test
  in the golden job, the review of STOP A by type of release), the history of the build log in one file per release,
  only merge commits, a README of one screen that describes both modes, Juan Merlo second author of the hub.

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
