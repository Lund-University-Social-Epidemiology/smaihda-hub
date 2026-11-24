# smaihda-hub

**What the hub is.** You give it a published table of aggregated statistics, or open survey microdata, with a binary outcome (a share of cases) by area and by sociodemographic stratum. It gives you back a package: a file of locked results, a full report and a two-page report sheet, in English, or with the report sheet in Swedish. The method is Simple-Means MAIHDA (S-MAIHDA), which describes how much of the differences between individuals the areas and the intersectional strata structure, as set out in the S-MAIHDA preprint (Merlo et al. 2026, doi:10.64898/2026.08.17.26360592). Every number in a report comes from the locked results file and is checked against it.

**The steps every user takes**
1. Fill in the request: [`templates/request_template.md`](templates/request_template.md).
2. Prepare the data file as it is published, CSV or Excel.
3. Run the analysis, by one of the three routes below.
4. Receive the package.

**Route A, with an AI assistant that has GitHub access** ([user guide, Route A](docs/user_guide.md#4-route-a-with-an-ai-assistant)). The setup, once:
- create a project in the assistant (in Claude, a Project; or the assistant's equivalent);
- give it read access to the two repositories, `smaihda-hub` and `smaihda`;
- paste [`docs/claude/project_instructions.md`](docs/claude/project_instructions.md) as its instructions.

Then, for each analysis, start a new chat in the project, attach the filled request and the data file, and send this first message:
```
This is an analysis chat. The filled request template and the data file are attached.
```
The assistant stops twice. At the first STOP it shows the data report and a draft specification, and you approve or change it. At the second it delivers the package.

**Route B, by hand with Python** ([user guide, Route B](docs/user_guide.md#5-route-b-by-hand-with-python)), after cloning with its submodule and `bash setup.sh`:
```
python run_analysis.py inspect --data <file> --profile <name or path>
python run_analysis.py stage1  --spec <spec.yaml> --out <folder>
python run_analysis.py run     --spec <spec.yaml> --out <folder>
```
Between `stage1` and `run`, read the data report, edit the draft specification `<ID>_spec_draft.yaml` and approve it as `<ID>_spec.yaml`.

**Route C, with R or Stata alone** ([user guide, Route C](docs/user_guide.md#6-route-c-with-r-or-stata-alone)): run the engine of `engine/r/` or `engine/stata/` on the stratum table that `stage1` writes, or on your own table in the ESS column schema.

Maintaining the hub: [`docs/maintenance/README.md`](docs/maintenance/README.md).

---

The changes of each version are in `CHANGELOG.md`, and the releases on GitHub. The hub is built from the analysis package of a study of waiting times in Swedish specialised care and from the package of an S-MAIHDA application to the European Social Survey, and is tested against both. `docs/how_the_hub_works.md` describes the pipeline, the defaults of the specification, the keys and the checks.

## Repositories
- `smaihda-hub` (this repository): the pipeline, templates, tests and documentation. Private until the study of waiting times, the first publication that mentions it, is submitted or posted as a preprint.
- `smaihda` (https://github.com/Lund-University-Social-Epidemiology/smaihda): the S-MAIHDA engine in Python, R and Stata. Public. Each version is the one published with a preprint, archived on Zenodo with a DOI, and pinned here as the submodule `engine/` at a fixed commit. Licensed under CC BY 4.0, the licence under which its authors published it with the S-MAIHDA and ESS preprints.

| Engine version | Commit | DOI |
|---|---|---|
| All versions (concept DOI) | | 10.5281/zenodo.24404837 |
| v1.9.0 | `6daa02248cbda03a859d8b1ae622046296142b4c` | 10.5281/zenodo.24404838 |
| v1.10.0, pinned in `engine/` | `1ec2dc474f74bae9e6f8060f2b075ee85328a6a8` | 10.5281/zenodo.24404839 |

## Getting the code
```
git clone --recurse-submodules https://github.com/Lund-University-Social-Epidemiology/smaihda-hub
cd smaihda-hub
bash setup.sh
```
Cloning this repository needs read access to it while it is private. The engine is fetched from the public `smaihda` repository without a credential, so GitHub Actions and the analysis chats need no token or repository secret for it. `setup.sh` stops if `engine/` is not at the pinned commit, installs R and lme4, the Python packages, Chromium for Playwright, the Carlito font and `pdftoppm` (poppler-utils) if they are absent, and records the versions in `environment_versions.txt`.

System requirements: Python 3.13 with the packages of `requirements.txt` (pinned at the tested versions), R with lme4, and, for the report sheet as PDF, Chromium for Playwright, the Carlito font and `pdftoppm` from poppler-utils (which writes the PNG previews of the sheet). `setup.sh` installs them with apt-get where they are absent. `run_analysis.py run` checks for Chromium and `pdftoppm` before the analysis and stops with a message if either is missing; `--no-pdf` runs without them.

## Running an analysis
The hub runs without Claude. `docs/how_the_hub_works.md` describes the pipeline, the keys and the checks.
```
python run_analysis.py inspect --data <file> --profile <name or path>   # columns and values (CSV or Excel), to draft a spec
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
One YAML file per analysis, `<ID>_spec.yaml`, validated and locked by `hub/spec.py`. `templates/spec_template.yaml` explains every field; the specs of `tests/` are complete examples. In short: `id`, `purpose`, `level` (`standard` or `publication`); `source` (the source profile that reads the data, by its name in `profiles/` or the path of a profile file, the dataset, URL, extract date, legal status, licence, and each file with its SHA-256); `outcomes` (alias, label, the measures of the numerator and denominator, the direction, optional published totals as checksums); `area` and `sociodemographic` (the dimensions and their categories, in the order that numbers the strata); `period` (the periods, whether they are pooled, and the period in words, singular and plural); `masking` (the primary handling of masked cells and the sensitivity handlings); `settings` (the engine settings and the size below which a stratum counts as small; defaults apply when omitted); `figures` and `report` (examples and texts); with `report_language: sv`, the Swedish words of the report sheet in an `sv` block beside each word. An outcome may declare units in the published totals that belong to no stratum (`outcomes[].outside_grid`, a sex or an age group outside the published categories), which are then derived, reconciled and reported, not analysed. `status` (preliminary or final), `source.breaks` (known breaks in the reporting, reported and never acted on), `exclude_area_periods` (area-periods left out on the user's decision, each with its reason and source) and `rerun_of` (the delivery a rerun replaces) are recorded in the reports, the analysis log and the registry row. The source profiles of `profiles/` are `socialstyrelsen_sdb` (wide Excel exports of Socialstyrelsen's statistical database, by month), `socialstyrelsen_sdb_year` (the same by year), `long_table` (a long table in CSV or Excel, one row per area, period, category and measure), `stratum_table` (a stratum table in the ESS column schema) and `microdata_csv` (open respondent records, with optional survey weights). A source that none of them reads gets a profile file of its own, drafted in stage 1, which travels with the analysis.

## Scope of the hub
The hub serves any binary outcome of an indicator published as counts by area and sociodemographic stratum, or of open survey records. Where an analysis departs from what this release is built and tested for, the hub refuses or warns with a message that names the question for the user; nothing is done silently. The analysis chat asks about each empty field of the request, and about anything the request needs from its section "What the hub does not do", before a specification is locked.

| | |
|---|---|
| **Does** | Reads four kinds of source with the profiles of `profiles/`, or any other with a profile file given by its path: Excel exports of Socialstyrelsen's statistical database, by month (`socialstyrelsen_sdb`) or by year (`socialstyrelsen_sdb_year`), long tables in CSV or Excel (`long_table`), stratum tables in the ESS column schema (`stratum_table`, which builds the margins from the strata) and open respondent records (`microdata_csv`). A wide export or a long table of strata only, with no masked cell, builds its margins from the strata (`margins.generate` of its profile). Units in the published totals outside the stratum grid, declared in the specification (`outcomes[].outside_grid`), reported and not analysed. Survey weights, as sensitivity versions beside the unweighted main analysis. One or more periods pooled into one analysis, or a single cross-section. Masked cells: complete case as the primary handling, H2 to H6 as sensitivity analyses. One or more outcomes, one column each on the report sheet. Levels standard and publication. The full report in English; the report sheet in English, or in Swedish with the English sheet beside it. |
| **Small strata** | A stratum with fewer than `settings.minn` individuals (10 by default) is handled by the rule of the engine: it is left out of the measures that give every stratum the same weight (the size-standardised VPC\*, coAUC\*, coAUC\*EAR, the EAR of the areas, the size-standardised decomposition and its shares CCI, G and CMI), and it keeps its own share, its Wilson interval and its place in every measure that counts individuals (the crude shares, the crude VPC, the coAUC, the classification of Question 6). The full report states how many strata this concerns and which measures leave them out; Figures 3b and 3c hatch them and Figure S2 leaves them out. `minn: 1` puts every stratum in every measure. A stratum with fewer than `settings.small_stratum` individuals (30) and at least minn enters every measure but is not drawn in Figure 3a or the strip plots of the report sheet. |
| **Benchmark** | An optional benchmark (target) share per outcome, `outcomes[].benchmark` with its value and source, validated at locking. It applies to the analysed case, where a higher share is worse, so it is met at or below it; a benchmark stated for the published direction is converted (at least 80% within 90 days is at most 20% long waits) and both values are recorded. The full report states it and compares it with the overall share, the areas (crude share and EAR) and the strata; the report sheet draws it as a line beside the overall share and names it in Question 1. Recommendations from a benchmark (universal or targeted strategies) are not part of this release. |
| **Tested ranges** | The layout of the reports is checked in the tests for 3 to 25 areas, 2 to 12 sociodemographic strata and 1 to 2 outcomes (the waiting-time study, the Malmö table, the S8 toy example, the synthetic cases); every label of the report sheet is checked to lie inside its column and the page. The stress case (`tests/stress/test_stress.py`: 60 areas, 24 strata, 3 outcomes, level publication, once with strata from 10 individuals and once from 8, below minn) runs with every check passed, but its report sheet runs to more than two pages and Figure S2 is crowded. |
| **Refuses, with the question** | `period.pooled: false`; a primary masking handling other than complete case; `report_language` other than `en` or `sv`, and `sv` without the Swedish words of the sheet; a classification threshold other than the overall share; a source profile that does not follow the schema of `hub/profile.py`, or that changed after locking; an outcome without `higher_is_worse: true` (analyse the unfavourable case instead); fewer than two areas; a source that publishes no area or national totals (`hub/build_strata.py`, B10); published totals that exceed the strata with no declaration of units outside the stratum grid, or with one beside a masked cell or with other totals (B18); an area in which no stratum reaches `settings.minn`, or a sociodemographic stratum that reaches it in no area, since the size-standardised decomposition does not exist for them (`hub/build_strata.py`, B11; `hub/derived.py`, D9); example areas whose stratum of Figure 2 or Table 3 is below `settings.minn` (`hub/build_results.py`, R14); a benchmark outside 0 to 100, without its source, or not converted from the published direction. |
| **Warns, with the question** | More areas, strata or outcomes than the tested ranges: a warning in the analysis log and in the draft specification of stage 1, asking how the report sheet and the figures should present them. |
| **Untested** | The Stata validation kit is generated but not run in Stata before the release. The weighting path is tested against a published reference only with the ESS stratum table, which the repository does not hold. The random-effects comparison (level publication) has not been tried on sparse designs where glmer may not converge. Expected shares above 100% (a ceiling of the scale) are not treated as the floor is. |

The masking handlings H2 to H6 run by default. For an outcome without masked cells they are not run, and the analysis log and the results say so (`tests/golden/vt/test_sensitivity.py`: first visit has no masked cells). A source with masked cells must publish its margins: without area and national totals the build stops with its question (`tests/synthetic/test_synthetic.py`, the long table without its margins), and without a published one-way margin that a handling needs, the handling stops and names the area-period (`hub/sensitivity.py`, M6).

## After the release: a gap found in an analysis
1. The gap is recorded in the analysis log of the analysis that found it, and a build chat records it as a request in `docs/build_log.md` (`docs/claude/analysis_guide.md`, section 7).
2. A build chat fixes it on a new branch, never in an analysis.
3. It is released as a patch when no golden value changes, or as a minor version when it adds an option or a question, with every test and the golden job of GitHub Actions passing (the rule of `CHANGELOG.md`).
4. Each analysis records the hub version in its lock file; a rerun with a newer version is recorded in the analysis log.

## Reproducing a published study
Each published study has its own repository, which holds the specification, the data whose licence allows redistribution (the others are referenced by source and DOI or URL), the locked results and the reports, and which names the toolkit release that produced them. Clone that release of smaihda-hub with its submodule, run `bash setup.sh`, place the data at the paths of the specification (the SHA-256 of each file is checked), and run:
```
git clone --recurse-submodules --branch <release tag> https://github.com/Lund-University-Social-Epidemiology/smaihda-hub
python run_analysis.py run --spec <study repository>/<ID>_spec.yaml --out <folder>
```
The scalars and arrays of the new `<ID>_results_locked.json` must equal those of the study repository; its `meta` block differs only in the times of creation and locking (`python -m hub.compare_results` checks this).

What a rerun reproduces: on the machines tested (the build and review sessions and the GitHub runner), every simple-means value, interval limit and array of the locked results repeats exactly with the same inputs and the pinned versions. The values of the glmer fits of the random-effects comparison (level publication) repeat at the printed precision but can differ in about the seventh significant digit between processors, since the optimiser stops at a convergence tolerance; the golden test therefore compares them under the rule stated in `tests/golden/vt/re_tolerance.py`. Within one run, Python and R must agree to 8 decimals on every simple-means point estimate.

## Tests
```
bash tests/run_tests.sh [fast|golden|all]
```
writes `TEST_REPORT.md`. GitHub Actions (`.github/workflows/tests.yml`) runs the fast tests on every push and all tests on every tag, after the commands above, with no Claude taking part. The golden ESS tests need the ESS stratum table, given with the environment variable `SMAIHDA_ESS_TABLE`; without it they are skipped and the report says why.

## Method
S-MAIHDA is described in Merlo J, Bashir NZ, Rodriguez-Lopez M, Khalaf K, Öberg J, Perez-Vicente R. Describing health inequalities without distortion: Simple-Means MAIHDA vs Random-Effects MAIHDA. Version 2. medRxiv. 2026. doi:10.64898/2026.08.17.26360592. The hub follows the measures and the six questions of Merlo J, Öberg J, Rodriguez-Lopez M, Perez-Vicente R. Inequalities in self-rated health across European Union countries: a Simple-Means MAIHDA demonstration using the European Social Survey. Version 2. medRxiv. 2026. doi:10.64898/2026.10.20.26366006.

## How to cite
Cite the hub through `CITATION.cff`. Cite the engine with the S-MAIHDA preprint and the Zenodo DOI of the version used, for the pinned version: Merlo J, Bashir NZ, Rodriguez-Lopez M, Khalaf K, Öberg J, Perez-Vicente R. smaihda: Simple-Means MAIHDA for binary outcomes in Stata, Python and R. Version 1.10.0. Zenodo. 2026. doi:10.5281/zenodo.24404839.

## Use of generative AI
The hub is built and run with Claude (Anthropic). The design, the decisions and every step of the build, with its checks, are recorded in `docs/history/build_log_v1.0.0.md` for v1.0.0 and in `docs/build_log.md` from v1.0.1 on. Claude orchestrates and reports. All computation is done by the code in this repository and the pinned engine, and is tested against independent references.

## Licences
- Code: MIT, see `LICENSE`. The templates under `templates/` are under the same MIT licence, with the code.
- Documentation (this README and `docs/`): CC BY 4.0, see `LICENSE-docs`.
- The inputs and references of the golden cases under `tests/golden/`: published by others (or, for the waiting-time study, computed from published data), used unchanged, each file under its own licence (CC0 1.0 or CC BY 4.0 with attribution), listed in `tests/golden/LICENSES.md`.
- `hub/third_party/SI-4b_compare_re_R.R`: published with the ESS preprint, used unchanged, CC BY 4.0 with attribution (`hub/third_party/LICENSES.md`).
- The synthetic data under `tests/synthetic/data/`: MIT, with the code.
- The engine under `engine/` (the `smaihda` submodule): CC BY 4.0, see its own `LICENSE`.

The stratum table of the European Social Survey used by the golden ESS test is never part of the repository: it is derived from ESS data licensed under CC BY-NC-SA 4.0, and is rebuilt from the ESS files with the program in `tests/golden/ess/reference/SI-7_Data/` (see `tests/golden/ess/README.md`).

## Authors
Johan Öberg, Unit for Social Epidemiology, Faculty of Medicine, Lund University (ORCID 0000-0002-0701-5155). See `CITATION.cff`.

## Acknowledgements
Juan Merlo and Raquel Perez-Vicente.
