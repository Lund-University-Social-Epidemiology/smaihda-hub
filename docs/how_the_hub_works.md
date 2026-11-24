# How the hub works

smaihda-hub turns a published table, or open survey microdata, into a Simple-Means MAIHDA analysis whose every reported number can be traced to one locked file. This page describes the pipeline, the key system and the checks. The commands are in the README; the measures are defined in the S-MAIHDA preprint and the ESS preprint (version 2), with SI-B (S2 Text) for the formulas.

## Principles

- **One computation.** Every measure comes from the pinned engine (`engine/`, smaihda v1.10.0) or from the formulas of SI-B in `hub/derived.py`. No other program computes a reported measure.
- **One source of numbers.** Every number in a report is written from `<ID>_results_locked.json` through a key, and the report is checked against that file before delivery.
- **Locked decisions.** The specification is approved and locked with its SHA-256 before any measure is estimated. A run on a changed specification stops.
- **No correction by hand.** A failed check stops the run with exit status 1. Nothing is edited to make a check pass.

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

`hub/spec.py` applies these defaults where a specification omits a field (`DEFAULT_SETTINGS`, `DEFAULT_MASKING` and `with_defaults()`), and the analysis log gives each the source DEFAULT. The request template (`templates/request_template.md`) asks about the defaults marked with its section, and the analysis chat asks about each empty field of sections 2 to 6 of the request before a specification is locked (`docs/claude/analysis_guide.md`, section 4). `tests/unit/test_docs.py` compares this table with the code, so that the two cannot drift apart: a default in backticks must equal the value of the code, and a default in words is checked against the rule it states.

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
| `masking.primary` | `complete_case` | The only primary handling of the hub. Request, section 6 |
| `masking.sensitivity` | `[H2, H3, H4, H5, H6]` | Run for an outcome with masked cells, not run without them. Request, section 6 |
| `period.pooled` | `true` | The only option of the hub. Request, section 5 |
| `status` | `final` | Preliminary or final. The draft of stage 1 writes it as a commented line with its question, so that the field enters the specification only by the user's decision (USER in the analysis log; DEFAULT when left out); a preliminary analysis says so on the report sheet, in the full report, in the analysis log and in the registry row. Request, section 1 |
| `period.label` | `period` | The period in running text |
| `period.plural` | the label with an s | The plural of the period in running text ("censuses" must be given) |
| `units` | `{singular: individual, plural: individuals}` | The unit of the counts in running text |
| `outcomes[].case_words` | `{singular: case, plural: cases}` | The case in running text |
| `sociodemographic[].label` | the name of the dimension | The dimension in running text |
| `twin_dimension` | the first dimension when it has two categories, otherwise none | The pair of the most evident modification components (rule D5 of `hub/derived.py`) |

Required without a default: `id`, `purpose`, `level`, `report_language`, `source`, `outcomes`, `area`, `sociodemographic`, `period`. `report_language` is `en` or `sv`, the language of the report sheet (request, section 1), every outcome needs `higher_is_worse: true` (section 3), and the area at least two categories (section 4).

## Keys

A number is written as `{key|spec}`: the key names a value of the locked file, the spec its format (for example `1` for one decimal, `1%` for a percentage with one decimal, `ci1%` for an estimate with its interval, `n` for a count, `t` for a text of the specification). `hub/keys.py` renders the key and records the key, the spec, the written string, the section and the context in the keys file. Array values are addressed by path and row, for example `{arrays.areas.fv[cntry=AB].p|ci1%}`; `KEYS.md` lists every key and array. A writing project uses the same keys: `HANDOFF.md` of each package explains how.

## Checks

1. **Full report** (`check()`): every number token of the text must come from a key, as a multiset; each key's written string must equal its rendering; numbers written as words, formula spans not generated by the toolkit, the term "contextual AUC" and other style rules are refused; a swapped pair of numbers gives a CONTEXT warning. A text of the specification is set aside as a whole span, so that its numbers are accepted inside it only. `check_references()` finds a reference to a table or figure that the report does not hold, and `check_sensitivity_text()` a sentence on masked cells or sensitivity analyses that the locked rows do not support.
2. **Report sheet** (`check_sheet()`): the keys, every plotted mark against its stored value, the axis labels and band limits, a strict and a general number check, number words and style. A Swedish sheet is checked in its language: the numbers in their Swedish form (16,5 %, 2 665 119), the Swedish words of the strata, the bands and the areas, no decimal point, and a closed vocabulary, so that an English word left on the sheet is found.
3. **Figures** (`check_figures()`): every value drawn and every label printed against the locked file, and the treatment of small strata and of strata below `settings.minn` against the rule of each figure, with the sentences of the Methods section that describe them.

Before a run, `run_analysis.py` checks that the engine is at the pinned commit and that every file of the toolkit matches `MANIFEST.sha256`.

For a review: `python -m hub.compare_results <a> <b>` compares two locked results files (keys, scalars, arrays and the metadata, of which only the times of creation and locking may differ), `python -m hub.measure_sheet <html>` measures every text block of a report sheet against its column, and `bash setup.sh --check` reports what the environment lacks without installing anything.

## Tests

`tests/run_tests.sh` (or `python tests/run_tests.py`) runs the unit tests (among them `tests/unit/test_docs.py`: this table of defaults against the code, the records outside the manifest, and the paths named in the current documents), the golden cases (the waiting-time study, the ESS application, the Malmö table of the S-MAIHDA preprint, the S8 toy spreadsheet), the engine version test, synthetic data of known structure, the wording of the generated texts with the words of every spec of the tests, the configurations of a specification in a pairwise design (`tests/matrix/test_matrix.py`), and a suite of planted errors that the checks must catch. It writes `TEST_REPORT.md`, which names the commit it was produced from.
