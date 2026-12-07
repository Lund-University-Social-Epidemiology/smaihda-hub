# User guide

How to get an S-MAIHDA analysis from smaihda-hub, by one of three routes: with an AI assistant, by hand with Python, or with R or Stata alone. The pipeline, the defaults, the keys and the checks are described in `docs/how_the_hub_works.md`, which this guide does not repeat.

You are the **requester**: you make the choices of an analysis, in the request and at each stop. The **maintainer**, Johan Öberg, decides the data gate where the status of the data is unclear, receives the gaps of the toolkit, and makes its releases.

## 1. What goes in and what comes out

**What goes in.** A binary outcome, a share of cases where a higher share is worse, by area and by sociodemographic stratum, from one of two kinds of data. Where the published share is favourable (a higher share is better), answer No to "Is a higher proportion worse?" in the request and name the unfavourable case: where the source publishes only the favourable count, the hub forms the unfavourable case as the denominator minus the published count, row by row, from the numbers read. The kinds of data:
- statistics already published in aggregated form by a public source, as counts by area, stratum and period (for example the statistical databases of Socialstyrelsen or SCB, or Kolada);
- openly available anonymised survey microdata, one row per respondent, used under their licence (for example the European Social Survey).

A source that reports the areas alone, or the sociodemographic strata alone, without the strata by area (a one-way table of a published article or report), is analysed with that grouping alone (`design: areas` or `design: strata`, request section 4): the reports answer Questions 1, 3, 5 and 6 for the groups, and Questions 2 and 4, which need the strata by area, read "Not applicable: the source does not report the strata by area." A table printed in a published PDF is read by the hub from the PDF itself (section 3).

Register microdata, pseudonymised data, unpublished tables from the systems of a region or an agency, and data covered by secrecy are never analysed. The data file is read as it is published, CSV or Excel, with a source profile (section 3).

**What comes out.** A package, `<ID>_package.zip`, with:
- `<ID>_results_locked.json`, the locked results: every measure with its interval and its provenance (the SHA-256 of the data, the specification, the source profile, the engine and the toolkit). A long CSV and an Excel overview give the same numbers for reading.
- `<ID>_full_report.md` and `.docx`, the full report in English, with every number written from a key of the locked results, and its keys file.
- `<ID>_report_sheet.pdf`, the report sheet: two pages, point estimates only, in English or in Swedish. A Swedish sheet comes with the English one beside it (`<ID>_report_sheet_en.pdf`).
- The data report, the locked specification, the analysis log and `HANDOFF.md` for a writing project; at level publication, also the random-effects and bootstrap comparisons, the full set of figures and the Stata validation kit.

**How to read the report sheet.** Page 1 rates two measures on the bands of Table 1 of the S-MAIHDA preprint, from absent to very large, an approximate guide: coAUC\*, which gives every stratum the same size and shows how strongly the area and the strata structure the share (the general contextual effect), and coAUC, which counts individuals and shows how well they identify the cases (the discriminatory accuracy). Each is given for the strata and for the area as the only context. Below, one panel per outcome draws the share of each area, crude (filled dot) and standardised for the dimensions (open dot), and the share of each stratum in each area, with the share of the stratum in all areas as a bar and the overall share as a dashed line. Page 2 answers the six questions of the ESS preprint for each outcome, in one or two sentences each, with the measure behind each answer. The intervals are in the full report.

## 2. The request

Copy `templates/request_template.docx`, the request in Word (Windows or Mac), in English, and fill in what you know: type in the grey fields and tick the boxes, one box for each choice unless the question says otherwise. Each answer stands in a field with a fixed tag, through which the analysis chat reads it (`python -m hub.request_template parse <file>`). The sections are the requester (not written in any report), the analysis (short name, purpose, package, language of the report sheet, how the analysis runs), the data (with the data file, which is always attached, the files that describe the data, and for a table in a published article or report its DOI, page and number), the areas, groups and period (with the design, the geographic level and the unit of analysis), the outcome, the settings with their grey defaults, and the rules for cases that only the data show; Appendix A holds outcomes 2 and 3, and Appendix B the advanced options. The form asks for no word forms: the analysis chat writes the words of the reports in English and Swedish from the request and the data, and the data report lists them. An empty field is not an error: the analysis chat proposes a value in the draft specification, or asks you, before the specification is locked. Keep a default unless you have a reason to change it. The section "What the hub does not do" lists what stops an analysis, so that it can be settled before it starts.

## 3. The data file

**Tables that work as published.** The profiles of `profiles/` read:
- `socialstyrelsen_sdb`: a wide Excel export of Socialstyrelsen's statistical database, one column block per month;
- `socialstyrelsen_sdb_year`: the same export with the year as the period, one column block per year;
- `long_table`: a long table, CSV or Excel, one row per area, stratum or published total, and period, one column per measure;
- `stratum_table`: a stratum table in the ESS column schema, one row per area, stratum and outcome, with `n` and `cases`;
- `microdata_csv`: survey records, one row per respondent, with optional survey weights.
- `published_pdf_table`: a table of a published article or report, read from its PDF by the hub (`python -m hub.pdf_table`), with the DOI, the page and the number of the table given in the request; the hub checks every printed percentage and the printed total, and the data report shows the table it read beside the page.

With one grouping the table holds one row per area (design areas) or per stratum (design strata) and the national total; a masked area is derived from the national total, and masked strata from the national margins.

A table of counts must publish its totals (the area totals and the national totals, and the one-way margins where cells are masked), so that the build can check the strata against them; a table of strata only without masked cells builds its totals from the strata (`margins.generate: true` in a copy of its profile). When the published totals count units that belong to no stratum (a sex or an age group outside the published categories), the build stops and asks; you then declare them in the specification (`outcomes[].outside_grid`, with what they are and where that comes from), and they are reported and not analysed.

**What a source profile is.** A short YAML file that says how a file is read: which reader of the hub, the layout (for an Excel file the sheet and the row of the column names; for a CSV file the delimiter and the encoding), the codes of masked or missing cells with their meaning and source, and the published totals. It holds no code. Which columns are the area, the dimensions, the period and the measures is stated in the specification, not in the profile.

**When a new profile is needed.** When no profile of `profiles/` reads the file: another layout, other codes, a header row further down. Then a profile file is drafted with you in stage 1, usually a copy of `long_table.yaml` with its layout and codes changed, saved beside the specification, and named in it by its path (`source.profile: my_source.yaml`). You approve it with the specification at the first STOP. Its SHA-256 is locked with the specification, recorded in the provenance of the results, and the file is copied into the package, so that the analysis can be rerun. A profile that proves general is added to `profiles/` in a later release. The data are never converted by a script of their own: the profile describes the published file as it is.

## 4. Route A, with an AI assistant

**The first time.** Create a project in the assistant. With Claude, a project of Claude Code is the recommended environment: `docs/claude/setup_claude_code.md` sets it up, `CLAUDE.md` of the repository holds the rules of the project instructions, and each analysis and each review runs in a thread of its own. A Project of claude.ai is the alternative for simpler use (another assistant has its equivalent); for it:
- give it access to the two repositories on GitHub, `Lund-University-Social-Epidemiology/smaihda-hub` and `Lund-University-Social-Epidemiology/smaihda` (the second is public; the first is private until the waiting-time study is published, so the assistant needs your GitHub account);
- paste `docs/claude/project_instructions.md` as the instructions of the project;
- keep two documents in the project: `claude/HUB_changelog.md`, which names the release in force (its tag and commit, the engine, the known defects), and `claude/HUB_registry.md`, a row per analysis delivered. A build chat writes the first after each release, and the analysis chat adds a row to the second.

**An analysis chat.** For each analysis, start a new chat in the project, attach the filled request, the data file and the files that describe it, and write: "This is an analysis chat. The filled request template and the data file are attached." The assistant follows `docs/claude/analysis_guide.md` of the release in force, and states in its first answer the tag and the commit of the release, which you can compare with the release on GitHub. It clones the release, checks it against its manifest, reads the request and the data with a profile (or drafts one with you), asks about each empty field of the request, and runs stage 1.

**The mode.** Section 2 of the request chooses how the assistant stops:
- **Stop at exceptions** (the default). The request answers in advance what the stops would ask: whether the unit is a person, the known breaks, the area-periods to leave out, and a rule for each case that only the data show (section 7 of the request: an area or a stratum below the minimum size, units outside the stratum grid). The assistant checks that the request is complete and agrees with the data, runs stage 1, and where the data report shows nothing that the request leaves open (a request is always final; the maintainer makes an analysis preliminary), locks the specification and runs to the package without stopping. It stops where the status of the data is unclear, where a check fails or the toolkit refuses, and where the data show a case that the request does not settle. Each rule that it applies stands with its case in the analysis log and in the full report.
- **Stop at each step.** After stage 1 the assistant shows you the data report and the draft specification (and a new profile, if one is needed). You approve them or change them. The approved specification is locked before any measure is estimated.

In both modes, once every check has passed, the package is reviewed in a review chat (`docs/maintenance/analysis_review_prompt.md`) before it is delivered to you, and the assistant then adds a row to the registry, with the mode and the outcome of the review.

**What the assistant may and may not do.** It may read and inspect your data, draft the specification and a profile, run the toolkit of the release in force, and write its own observations in the section "Analyst notes" of the full report, with keys. It may not edit or patch the toolkit, commit to either repository, compute a reported measure with code of its own, type a number by hand, or work around a refusal. A gap (something the toolkit cannot do) is described to you as the text of a GitHub issue, and a build chat fixes it in a new release.

Another assistant can follow `docs/claude/analysis_guide.md` in the same way: it is written for any assistant that can clone a repository and run Python and R.

## 5. Route B, by hand with Python

The hub's own pipeline, with R for the twin of the engine and the random-effects comparison.

1. Clone the release with its submodule and set up the environment:
   ```
   git clone --branch <tag> --recurse-submodules https://github.com/Lund-University-Social-Epidemiology/smaihda-hub
   cd smaihda-hub
   bash setup.sh
   ```
   `setup.sh` installs what is missing (R with lme4, the Python packages, Chromium for the PDF of the report sheet) and records the versions.
2. `python run_analysis.py inspect --data <file> --profile <name or path>` lists the columns of the file and their values, to draft a specification; for a wide export of the statistical database, its title, index columns with their values, periods, measures, codes and footer.
3. Copy `templates/spec_template.yaml`, which explains every field, and fill it in. The specs under `tests/` are complete examples (`tests/golden/vt/spec.yaml`).
4. `python run_analysis.py stage1 --spec <spec.yaml> --out <folder>` reads the data, builds the stratum tables and writes the data report and a draft specification `<ID>_spec_draft.yaml`, with the published totals as checksums. It estimates nothing.
5. Read the data report. Edit the draft where it needs it, check every field against the data report, and save it as `<ID>_spec.yaml`: that is your approval.
6. `python run_analysis.py run --spec <ID>_spec.yaml --out <folder>` locks the specification with its SHA-256, checks the toolkit against its manifest, runs the engine in Python and in R, the derived quantities and the sensitivity analyses, writes the locked results, renders the reports and checks them, and builds the package.

The checks that must pass: the checksums of the build, Python and R agreeing to 8 decimals on every point estimate, every number of the full report and of the report sheet against the locked results, the figures, and the layout of the report sheet. A failed check stops the run with exit status 1, and `<ID>_checks.txt` says which; nothing is corrected by hand.

## 6. Route C, with R or Stata alone

The engine is in `engine/r/` (`S3_File_smaihda_R.R`, base R) and `engine/stata/` (`smaihda.ado`, Stata 14 or later), as published with the S-MAIHDA and ESS preprints; `engine/README.md` says how to run it. It runs on a stratum table in the ESS column schema, one row per stratum and outcome, with the columns `area`, `strata_sociodem_id`, `strata_global_id`, `outcome`, `n` and `cases`: the table `<ID>_stratum_table_<outcome>.csv` that `stage1` writes, or your own.

The engine prints the measures of S-MAIHDA, with bootstrap intervals: the variance partition (the crude VPC and CCI, and the standardised VPC\*, uncorrected and corrected), coAUC and coAUC\* for the strata and for the area, coAUC\*EAR, the classification of the high-risk strata at the overall share (sensitivity, specificity, positive predictive value), and the contextual decomposition into CCI, G and CMI. Without the hub you do not get the derived quantities of SI-B of the ESS preprint (the EAR of each area and the four terms of each stratum), the sensitivity analyses of masked cells, the reports, the keys, or the checks of the reports against the results.

At level publication, the package of the hub holds a Stata validation kit: the stratum tables and a do-file that runs `smaihda` with the expected values of the hub in its header, for an independent check in Stata.

## 7. Where to find more

- The defaults of the specification: `docs/how_the_hub_works.md`, section "Defaults of the specification".
- The rules of the reports (numbers, terms, content, style, and the Swedish glossary of the report sheet): `docs/reporting_rules.md`.
- The method: the S-MAIHDA preprint (doi:10.64898/2026.08.17.26360592) and the ESS preprint (doi:10.64898/2026.10.20.26366006), cited in `README.md`.
- A gap, something the hub cannot do: it is recorded in the analysis log, described as the text of a GitHub issue, and fixed by a build chat in a new release (`docs/claude/analysis_guide.md`, section 7, "A gap"; `docs/maintenance/README.md`).

## 8. Words used here

One line per word, as this guide and the documents of the hub use it.

**The words of the hub**
- **stratum**: a group of individuals defined by a category of each sociodemographic dimension (for example women aged 65 to 80 with a high income, born in Sweden), within an area or across all areas.
- **masked cell**: a count that the publisher does not show, usually because it is small (marked "X" or another code).
- **request**: the form in Word (`templates/request_template.docx`) in which the requester orders an analysis.
- **source profile**: a short YAML file that says how a data file is read: the reader, the layout, the codes and the published totals.
- **specification**: the YAML file that states every choice of an analysis (the data, the areas and strata, the outcome, the settings, the words of the reports).
- **lock**: the step that fixes the specification and its files by their SHA-256 before any measure is estimated. A locked specification cannot change.
- **stage 1 and stage 2**: stage 1 reads the data, checks them and writes the data report and a draft specification; stage 2 (`run`) runs the analysis from the locked specification.
- **data report**: the report of stage 1 on the data: what was read, the checks, the strata and the words of the reports.
- **locked results**: the file of every measure of an analysis with its interval and provenance, from which every number of the reports is written.
- **key**: the name of one number in the locked results, such as `<outcome>.AUC_s`. A report writes a number only through its key.
- **package**: what an analysis delivers: the locked results, the full report, the report sheet, the data report, the specification and the log.
- **STOP**: a point at which a chat waits for a person's approval: the requester in an analysis, the maintainer in a build (STOP A, the plan; STOP B, the report).
- **release in force**: the release of the hub that analyses use, named in `claude/HUB_changelog.md`.
- **workflow**: a set of automatic steps that GitHub runs, here the tests of each commit and the attachments of a release.
- **golden test**: a test that compares the hub with results published or computed independently, such as the waiting-time study.
- **data gate**: the rule of the hub on which data may enter: only statistics published in aggregated form and open anonymised survey microdata.
- **route (A, B, C)**: the way an analysis is run: A with an AI assistant in a project, B by hand with Python, C with the engine alone in R or Stata.
- **mode (exceptions, steps)**: how an analysis chat stops: only where the data show something that the request does not settle (exceptions), or at each step (steps).
- **requester**: the person who orders an analysis, makes its choices and receives its package.
- **maintainer**: the person who decides the data gate where it is unclear, starts the builds and does every merge, tag and release.

**The words of GitHub**
- **repository**: the folder of files and its history on GitHub, here `smaihda-hub` and `smaihda`.
- **main**: the main branch, which holds the code of the last release.
- **branch**: a line of commits beside `main`, such as `build/v<version>` of a build.
- **commit**: one saved change of the repository, with its message.
- **SHA**: the identifier of a commit, 40 characters, often shortened to the first 7.
- **pull request**: a request to merge a branch into `main`, which shows its changes.
- **merge commit**: the commit that joins a branch into `main` and keeps its commits, the only way the repository allows.
- **tag**: a fixed name for one commit, such as `v1.5.0`.
- **release**: a tag with its notes and attachments, published on GitHub.
- **assets**: the files attached to a release (`MANIFEST.sha256`, `KEYS.md`, `TEST_REPORT.md`).
- **Actions**: the service of GitHub that runs the workflows.
- **raw file**: the text of a file as it is stored, which "Copy raw file" copies.
- **issue**: a note on GitHub that describes a problem or a request.
