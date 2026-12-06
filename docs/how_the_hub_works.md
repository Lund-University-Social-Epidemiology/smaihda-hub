# How the hub works

smaihda-hub turns a published table, or open survey microdata, into a Simple-Means MAIHDA analysis whose every reported number can be traced to one locked file. This page describes how to get and run the code, the specification, the pipeline, the key system, the checks and the tests. The measures are defined in the S-MAIHDA preprint and the ESS preprint (version 2), with SI-B (S2 Text) for the formulas.

## Principles

- **One computation.** Every measure comes from the pinned engine (`engine/`, smaihda v1.10.0) or from the formulas of SI-B in `hub/derived.py`. No other program computes a reported measure.
- **One source of numbers.** Every number in a report is written from `<ID>_results_locked.json` through a key, and the report is checked against that file before delivery.
- **Locked decisions.** The specification is approved and locked with its SHA-256 before any measure is estimated. A run on a changed specification stops.
- **No correction by hand.** A failed check stops the run with exit status 1. Nothing is edited to make a check pass.

## Getting the code
```
git clone --recurse-submodules https://github.com/Lund-University-Social-Epidemiology/smaihda-hub
cd smaihda-hub
bash setup.sh
```
Cloning this repository needs read access to it while it is private. The engine is fetched from the public `smaihda` repository without a credential, so GitHub Actions and the analysis chats need no token or repository secret for it. `setup.sh` stops if `engine/` is not at the pinned commit, installs R and lme4, the Python packages, Chromium for Playwright, the Carlito font and `pdftoppm` (poppler-utils) if they are absent, and records the versions in `environment_versions.txt`.

System requirements: Python 3.13 with the packages of `requirements.txt` (pinned at the tested versions), R with lme4, and, for the report sheet as PDF, Chromium for Playwright, the Carlito font and `pdftoppm` from poppler-utils (which writes the PNG previews of the sheet). `setup.sh` installs them with apt-get where they are absent. `run_analysis.py run` checks for Chromium and `pdftoppm` before the analysis and stops with a message if either is missing; `--no-pdf` runs without them.

## Running an analysis
The hub runs without Claude. The pipeline, the keys and the checks are described below.
```
python -m hub.request_template parse <filled request.docx>          # the answers of the request, through its keys
python run_analysis.py inspect --data <file> --profile <name or path>   # columns and values (CSV or Excel), or a wide export, to draft a spec
python run_analysis.py stage1  --spec <spec.yaml> --out <folder>    # stratum tables, data report, <ID>_spec_draft.yaml
python run_analysis.py run     --spec <spec.yaml> --out <folder>    # the analysis, the reports, the checks, the package
                               [--decisions <decisions.md>]         # the decisions of the chat, in the analysis log
python -m hub.compare_results <a>_results_locked.json <b>_results_locked.json   # two runs of one analysis, compared
python -m hub.measure_sheet <ID>_report_sheet.html                  # every text block of a sheet against its column
bash setup.sh --check                                               # what the environment lacks, installing nothing
```
`stage1` estimates nothing: it reads the data with the source profile, builds the stratum tables and writes the data report and a draft of the specification, for approval. `run` locks the approved specification with its SHA-256 in the output folder (or checks the lock already there), checks the toolkit (the engine commit, every file against `MANIFEST.sha256`), runs the engine in Python and R, the derived quantities and the sensitivity analyses, writes `<ID>_results_locked.json`, renders the full report and the report sheet from it, checks them, and builds `<ID>_package.zip` (`<ID>_r<n>_package.zip` for a rerun, `rerun_of` in the specification) with the row of the registry. A failed check stops the run with exit status 1; nothing is corrected, and every command ends a refusal or a stop with `STOP: <message>`. `--decisions` places a file of decisions taken in the chat below the table of the analysis log, with its SHA-256, before the package and its manifest are built. `--no-pdf` writes the report sheet as HTML only; the layout of the sheet is then checked if Chromium for Playwright is installed, and otherwise reported as not checked. The golden VT case is a complete example:
```
python run_analysis.py run --spec tests/golden/vt/spec.yaml --out <folder>
```

## The specification
One YAML file per analysis, `<ID>_spec.yaml`, validated and locked by `hub/spec.py`. `templates/spec_template.yaml` explains every field; the specs of `tests/` are complete examples. In short: `id`, `purpose`, `level` (`standard` or `publication`); `source` (the source profile that reads the data, by its name in `profiles/` or the path of a profile file, the dataset, URL, extract date, legal status, licence, and each file with its SHA-256); `outcomes` (alias, label, the measures of the numerator and denominator, the direction, optional published totals as checksums); `area` and `sociodemographic` (the dimensions and their categories, in the order that numbers the strata); `period` (the periods, whether they are pooled, and the period in words, singular and plural); `masking` (the primary handling of masked cells and the sensitivity handlings); `settings` (the engine settings and the size below which a stratum counts as small; defaults apply when omitted); `figures` and `report` (examples and texts); with `report_language: sv`, the Swedish words of the report sheet in an `sv` block beside each word. An outcome may declare units in the published totals that belong to no stratum (`outcomes[].outside_grid`, a sex or an age group outside the published categories), which are then derived, reconciled and reported, not analysed. `status` (preliminary or final), `source.breaks` (known breaks in the reporting, reported and never acted on), `source.documents` (the files that describe the data, listed with their SHA-256 and packaged where their licence allows), `source.unreported_expected` (the area-periods that the source says are not reported, compared with the data), `exclude_area_periods` (area-periods left out on the user's decision, each with its reason and source) and `rerun_of` (the delivery a rerun replaces) are recorded in the reports, the analysis log and the registry row. The source profiles of `profiles/` are `socialstyrelsen_sdb` (wide Excel exports of Socialstyrelsen's statistical database, by month), `socialstyrelsen_sdb_year` (the same by year), `long_table` (a long table in CSV or Excel, one row per area, period, category and measure), `stratum_table` (a stratum table in the ESS column schema) and `microdata_csv` (open respondent records, with optional survey weights). A source that none of them reads gets a profile file of its own, drafted in stage 1, which travels with the analysis.

## Pipeline

| Stage | Module | What it does |
|---|---|---|
| Read | `hub/ingest.py` with a source profile (`hub/profile.py`) | The profile is a profile of `profiles/` named in the spec, or a profile file given by its path, validated against the schema of `hub/profile.py`. A long table is read from CSV or from Excel (`read_table()`), a wide export of the statistical database by month or by year (`period_format: year`), with the index columns counted from the year row where the profile leaves out `index_columns`. Reads the source file into cells: area, period, category of each dimension, measure, value, with the masked and missing cells marked. A table of strata only builds its margins from the strata (`margins.generate`, both readers), where no cell is masked; an area-period not reported in any cell gets an area total that is not reported. Microdata are aggregated, with the records left out counted by reason and the weight sums kept when the spec names weights. |
| Build | `hub/build_strata.py` | Separates the published margins from the stratum rows, builds one stratum table per outcome in the ESS column schema, applies the handling of masked cells, checks the published totals, the additivity of the margins and the series by period, and writes the data report. For an outcome that declares units outside the stratum grid (`outcomes[].outside_grid`), derives them where every stratum cell of the area-period is visible (the area total less its strata, with the same rule for each published one-way margin), reconciles published = analysed + masked + outside the grid, and reports them by area and period. An area-period left out on the user's decision (`exclude_area_periods`) leaves the stratum tables as one not reported does and is counted as left out in the reconciliation. The data report also lists the known breaks of the source (`source.breaks`), marks an anomaly flag at the first period of a break, and gives the share of cases by area and period from the published area totals. |
| Lock | `hub/spec.py` | Validates the specification, records the SHA-256 of the spec, the data and the source profile, the toolkit commit and the engine commit. A run on a changed spec or a changed profile stops. Every text of the specification that a report quotes (`quoted_texts()`) passes the style checks of the reports before any estimate; a refused text stops the locking with the path of the field and the word. |
| Engine | `hub/run_engine.py`, `hub/r_twin/` | Runs the Python engine and the R engine on the same tables. Python and R must agree to 8 decimals on every point estimate. |
| Derived | `hub/derived.py` | The quantities of SI-B that the engine does not return: the four terms of each stratum (EAR, country or area ARD\*, shared stratum ARD component, modification component), their ranges, the Tjur reading, the floor of the scale, the most evident modifications (rule D5). By the rule of the engine, the quantities that give every stratum the same weight use the strata with at least `settings.minn` individuals, and the others use every stratum (D10). |
| Sensitivity | `hub/sensitivity.py` | Each handling of masked cells and each weighted version beside the main analysis. |
| Publication level | `hub/bootstrap_compare.py`, `hub/re_compare.py`, `hub/stata_kit.py` | The three bootstrap intervals, the random-effects comparison (lme4), and the kit for an independent check in Stata. |
| Results | `hub/build_results.py`, `hub/catalogue.py` | Writes `<ID>_results_locked.json`: every scalar with its unit, interval and source, the arrays (areas, strata, cells, tables, with the cases and the share of each area-period in Table A), and the provenance, with the status of the analysis and the delivery that a rerun replaces. Every key must be in the catalogue (`KEYS.md`). |
| Reports | `hub/tables.py`, `hub/figures/`, `hub/report_full.py`, `hub/report_sheet.py` | The tables, the figures, the full report (Markdown and Word) and the two-page report sheet, each with its keys file. With `report_language: sv`, the report sheet in Swedish (`hub/sv.py`: the fixed phrases, the glossary and the Swedish words of the spec) and the English sheet beside it. Descriptive statements that depend on a value (bands, largest, smallest, both) are written by rules in code. |
| Check | `hub/check_report.py`, `hub/check_numbers.py` | The three checks described below. |
| Package | `run_analysis.py`, `hub/manifest.py` | The analysis log, with the decisions of the chat given with `--decisions` below its table, `HANDOFF.md`, the row of the registry (`<ID>_registry_row.md`) and `<ID>_package.zip` (`<ID>_r<n>_package.zip` for a rerun) with its own `MANIFEST.sha256`. Data files whose licence does not allow redistribution are referenced by source, not copied. |

## Defaults of the specification

`hub/spec.py` applies these defaults where a specification omits a field (`DEFAULT_SETTINGS`, `DEFAULT_MASKING` and `with_defaults()`), and the analysis log gives each the source DEFAULT. The request template (`templates/request_template.docx`, generated from `templates/request_fields.yaml`) asks about the defaults marked with its section, and the analysis chat asks about each empty field of sections 1 to 5 of the request and of its Appendix A that the analysis needs before a specification is locked (`docs/claude/analysis_guide.md`, section 4, "The stages"). `tests/unit/test_docs.py` compares this table with the code, so that the two cannot drift apart: a default in backticks must equal the value of the code, and a default in words is checked against the rule it states.

| Field | Default | Meaning |
|---|---|---|
| `settings.minn` | `10` | A measure that gives every stratum the same weight (VPC\*, coAUC\*, coAUC\*EAR, the EAR of the areas, the size-standardised decomposition with CCI, G and CMI) uses the strata with at least minn individuals, by the rule of the engine. Every other measure uses every stratum. Request, section 6 |
| `settings.small_stratum` | `30` | A stratum below it is not drawn in Figure 3a or in the strip plots of the report sheet, and is left out of the range of stratum shares in the text and of the most evident modification components of Question 2. Request, section 6 |
| `settings.B` | `2000` | Bootstrap replicates. Request, section 6 |
| `settings.seed` | `2026` | Seed of the bootstrap. Request, section 6 |
| `settings.bootstrap` | `within-context` | Resampling within each cell of an area and a stratum |
| `settings.interval` | `recentred and truncated percentile` | Intervals of the bootstrap |
| `settings.threshold` | `crude overall share` | Threshold of the classification of Question 6: a stratum at or above it is high risk. The only threshold of the hub; another is refused at locking. Request, section 6 |
| `settings.anomaly` | `{rule: national_share, low: 0.5, high: 2.0}` | An area-period is flagged when its share of the national total of the same period falls below 50% or above 200% of the area's median share over the included periods. Flags are reported in the data report, never acted on. The alternative rule `own_median` compares the area's own counts with their median. With one period the rule cannot flag and is not reported |
| `settings.anomaly_share` | `{z: 3, min_pp: 5}` | The rule on the share of cases: as the rule of the counts does, it compares each area-period with the nation in the same period, so that a change common to all areas is not flagged. An area-period is flagged when the difference between its share of cases (from the area totals) and the national share of the period departs from the median of that difference over the included periods of the area by more than both 3 binomial standard errors and 5 percentage points; at a known break (`source.breaks`) the median differences of each of its areas before and from the break are compared by the same limits. Flags are reported in the data report, the analysis log and the full report, never acted on. With one period the rule cannot flag and is not reported |
| `masking.primary` | `complete_case` | The only primary handling of the hub. Request, section 6 |
| `masking.sensitivity` | `[H2, H3, H4, H5, H6]` | Run for an outcome with masked cells, not run without them. Request, section 6 |
| `period.pooled` | `true` | The only option of the hub. Request, section 4 |
| `status` | `final` | Preliminary or final. The draft of stage 1 writes it as a commented line with its question, so that the field enters the specification only by the user's decision (USER in the analysis log; DEFAULT when left out); a preliminary analysis says so on the report sheet, in the full report, in the analysis log and in the registry row. A request is always final; the maintainer makes an analysis preliminary |
| `mode` | `steps` | How the analysis chat stops (v1.4.0): `exceptions` (the default of the request, Request, section 2) or `steps`, the flow of v1.3.0, which a specification without the field keeps. `docs/claude/analysis_guide.md`, section 4, "The stages" |
| `rules.no_stratum_reaches_minn` | `stop` | In mode exceptions, the rule for an area in which no stratum reaches minn, or a stratum that reaches it in no area: `stop`, or `minn_1` (with `settings.minn: 1`). Request, section 7 |
| `rules.outside_grid` | `stop` | In mode exceptions, the rule for units outside the stratum grid: `stop`, or `declare` (in `outcomes[].outside_grid`, with the meaning and the source of the request). Request, section 7 |
| `period.label` | `period` | The period in running text, given with its plural or not at all |
| `period.plural` | `periods` | The plural of the period, where neither word is given. With a label it is required: the hub forms no plural (v1.4.0), and an English plural that is the singular with an s after a consonant and y, or after s, x, z, ch or sh ("censuss"), is refused with its question |
| `units` | `{singular: individual, plural: individuals}` | The unit of the counts in running text, both words or neither (the plural is required with the singular, v1.4.0) |
| `units.person` | `true` | Whether the unit of the counts is a person. With `false` (a contact, a visit), the Methods of the full report and the data line of the report sheets say that the counts are of the unit, not of persons. The analysis chat writes it from the unit of analysis of the request (true only for a person or patient); without it, the draft of stage 1 writes the question as a commented line under `units`. Request, section 4 |
| `outcomes[].case_words` | `{singular: case, plural: cases}` | The case in running text, both words or neither (the plural is required with the singular, v1.4.0) |
| `sociodemographic[].label` | the name of the dimension | The dimension in running text |
| `twin_dimension` | the first dimension when it has two categories, otherwise none | The pair of the most evident modification components (rule D5 of `hub/derived.py`) |

Required without a default: `id`, `purpose`, `level`, `report_language`, `source`, `outcomes`, `area`, `sociodemographic`, `period`. `report_language` is `en` or `sv`, the language of the report sheet (request, section 1), every outcome needs `higher_is_worse: true` (section 3), and the area at least two categories (section 4).

## Keys

A number is written as `{key|spec}`: the key names a value of the locked file, the spec its format (for example `1` for one decimal, `1%` for a percentage with one decimal, `ci1%` for an estimate with its interval, `n` for a count, `t` for a text of the specification). `hub/keys.py` renders the key and records the key, the spec, the written string, the section and the context in the keys file. Array values are addressed by path and row, for example `{arrays.areas.fv[cntry=AB].p|ci1%}`; `KEYS.md` lists every key and array. A writing project uses the same keys: `HANDOFF.md` of each package explains how.

## Checks

1. **Full report** (`check()`): every number token of the text must come from a key, as a multiset; each key's written string must equal its rendering; numbers written as words, formula spans not generated by the toolkit, the term "contextual AUC" and other style rules are refused; a swapped pair of numbers gives a CONTEXT warning. A text of the specification is set aside as a whole span, so that its numbers are accepted inside it only. `check_references()` finds a reference to a table or figure that the report does not hold, and `check_sensitivity_text()` a sentence on masked cells or sensitivity analyses that the locked rows do not support. From v1.4.0, `check_margin_words()` refuses a total called published where the hub built the totals (also on the data report), `check_person_sentence()` requires the sentence that the counts are not of persons exactly where `units.person` is false (also on each report sheet), and `check_rules_applied()` requires each rule of the request that the analysis chat applied, with its case, in "Data and strata" and in the analysis log.
2. **Report sheet** (`check_sheet()`): the keys, every plotted mark against its stored value, the axis labels and band limits, a strict and a general number check, number words and style. A Swedish sheet is checked in its language: the numbers in their Swedish form (16,5 %, 2 665 119), the Swedish words of the strata, the bands and the areas, no decimal point, and a closed vocabulary, so that an English word left on the sheet is found.
3. **Figures** (`check_figures()`): every value drawn and every label printed against the locked file, and the treatment of small strata and of strata below `settings.minn` against the rule of each figure, with the sentences of the Methods section that describe them.

Before a run, `run_analysis.py` checks that the engine is at the pinned commit and that every file of the toolkit matches `MANIFEST.sha256`.

For a release: `python -m hub.manifest --tested <SHA>` checks the tested commit named, that its tree holds no filled checklist of its own version and that its `CHANGELOG.md` entry carries the date of the commit (`docs/maintenance/release_checklist.md`, step 1).

For a review: `python -m hub.compare_results <a> <b>` compares two locked results files (keys, scalars, arrays and the metadata, of which only the times of creation and locking may differ), `python -m hub.measure_sheet <html>` measures every text block of a report sheet against its column, and `bash setup.sh --check` reports what the environment lacks without installing anything.

## Tests

`tests/run_tests.sh` (or `python tests/run_tests.py`) runs the unit tests (among them `tests/unit/test_docs.py`: this table of defaults against the code, the records outside the manifest, and the paths named in the current documents), the golden cases (the waiting-time study, the ESS application, the Malmö table of the S-MAIHDA preprint, the S8 toy spreadsheet), the engine version test, synthetic data of known structure, the wording of the generated texts with the words of every spec of the tests, the configurations of a specification in a pairwise design (`tests/matrix/test_matrix.py`), and a suite of planted errors that the checks must catch. It writes `TEST_REPORT.md`, which names the commit it was produced from.

```
bash tests/run_tests.sh [fast|golden|all]
```
GitHub Actions (`.github/workflows/tests.yml`) runs the fast tests on every push and all tests on every tag, after the commands above, with no Claude taking part. The golden ESS tests need the ESS stratum table, given with the environment variable `SMAIHDA_ESS_TABLE`; without it they are skipped and the report says why.

## Use of generative AI
The hub is built and run with Claude (Anthropic). The design, the decisions and every step of the build, with its checks, are recorded in `docs/history/` (the build log of the first release and of each later release) and, for the build in progress, in `docs/build_log.md`. Claude orchestrates and reports. All computation is done by the code in this repository and the pinned engine, and is tested against independent references.
