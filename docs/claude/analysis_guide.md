# Analysis guide

What an analysis chat needs beyond the project instructions of the hub project (`docs/claude/project_instructions.md` of this release). An analysis chat runs one analysis with the release in force and delivers its package. It never edits, patches or rewrites toolkit code, never commits to either repository, and never computes a reported measure with code of its own.

## 1. Clone and check

These steps come first in every analysis chat, before stage 1. The tag and the commits are those that `claude/HUB_changelog.md` of the hub project names for the release in force.

1. Attach `Lund-University-Social-Epidemiology/smaihda-hub` to the session with read access (tool `add_repo`). While the repository is private, the clone needs Johan's GitHub account connected to Claude and the Claude GitHub App on the organisation. The engine repository `smaihda` is public and is fetched without a credential.
2. Clone the tag with its submodule, in a folder of its own:
   ```
   git clone --branch <tag> --depth 1 --recurse-submodules --shallow-submodules \
       https://github.com/Lund-University-Social-Epidemiology/smaihda-hub smaihda-hub
   ```
3. Check the commits against the changelog: `git -C smaihda-hub rev-parse HEAD` must give the hub commit, and `git -C smaihda-hub/engine rev-parse HEAD` the engine commit.
4. `cd smaihda-hub && bash setup.sh`. It stops if `engine/` is not at the pinned commit, installs what is absent (R and lme4, the pinned Python packages of `requirements.txt`, Chromium for Playwright, the Carlito font, poppler-utils) and writes `environment_versions.txt`.
5. `python -m hub.manifest --check`, from the root of the clone, must report 0 problems.

A difference at step 3 or 5 stops the chat. `python run_analysis.py run` checks two things again before it estimates anything: that the engine checkout is at the commit that the hub commit pins for `engine/` (it stops otherwise), and that every file listed in `MANIFEST.sha256` matches its SHA-256 (it stops on any file that differs or is missing). It does not check the hub commit against the tag or the changelog, which only step 3 does. Outside a git checkout it reports that the engine commit is checked through the manifest only. The option `--no-manifest` skips the manifest check and is for the development of the toolkit, never for an analysis.

## 2. Reading order inside the clone

1. This guide.
2. `docs/reporting_rules.md`: the rules for numbers, terms, content and style of every text written from a package.
3. `templates/request_template.md`: the request that starts an analysis, with its section "What the hub does not do".
4. `CHANGELOG.md`: what each release changed.

Then the request (a filled copy of `templates/request_template.md`) and the data file. The defaults of the specification are in `docs/how_the_hub_works.md`, section "Defaults of the specification", with the pipeline, the keys and the checks. `templates/spec_template.yaml` explains every field of the specification, and the specs under `tests/` are complete examples (`tests/golden/vt/spec.yaml`).

The method comes from the files of the hub project, which are read and never computed from:
- The S-MAIHDA preprint, version 2 (medRxiv, doi:10.64898/2026.08.17.26360592), with its supplementary files: the definitions and formulas.
- The ESS preprint, version 2 (medRxiv, doi:10.64898/2026.10.20.26366006), with its supplementary files, among them S2 Text (SI-B, the formulas, sections B.0 to B.7) and S4 Text (SI-D, the comparison with random-effects MAIHDA): the measures, the six questions and the wording. The ESS article is the template, used where the request needs it.
- Merlo J, Wagner P, Leckie G. A simple multilevel approach for analysing geographical inequalities in public health reports: the case of municipality differences in obesity. Health Place. 2019;58:102145. The origin of the bands of coAUC\* and coAUC, which the reports take from Table 1 of the S-MAIHDA preprint.
- The ESS stratum table is a file of the hub project for the golden ESS tests of a build chat (environment variable `SMAIHDA_ESS_TABLE`). It is derived from ESS data licensed CC BY-NC-SA 4.0, and it is never committed, never part of a package and never the data of an analysis.

Numbers come only from `<ID>_results_locked.json` of the analysis, and the decisions of an analysis from its locked specification `<ID>_spec.yaml` and its analysis log.

## 3. Data gate

The hub processes only:
- statistics already published in aggregated form by a public source (for example the statistical databases of Socialstyrelsen or SCB, Kolada), and
- openly available anonymised survey microdata used under their licence (for example the European Social Survey).

At intake, ask for the source, the dataset or URL, the extract date, the legal status and the licence. Stop if the data are register microdata, pseudonymised data, unpublished tables from the systems of a region or an agency, or data covered by secrecy, or if their status is unclear. Aggregating personal data into strata is itself processing of personal data, so microdata that are personal data are never aggregated in this project.

A licence that allows analysis does not always allow redistribution. Record the licence of every data file in the specification and the package (for example CC0 for Socialstyrelsen's statistical database, CC BY-NC-SA 4.0 for the European Social Survey, which then also applies to stratum tables derived from it). Data whose licence does not allow redistribution are referenced by source and DOI or URL in the package, never copied into it.

## 4. The stages

Each analysis gets an ID at intake, `<SOURCE>-<YYYYMMDD>-<short name>`. One chat runs one analysis in three stages. Claude reports to Johan and waits for his approval at each STOP. A decision that neither the request, the source profile nor the defaults settle is asked, never assumed. Examples: the direction of the outcome, the handling of masked cells, the pooling of periods, the categories of a stratum dimension, a sensitivity analysis. Each decision is recorded in the analysis log with its source (USER, ESS, METHOD, PROFILE, DEFAULT).

**The questions of the request.** Before it drafts or locks a specification, the analysis chat asks about each empty field of sections 2 to 6 of the request, and about anything the request needs from its section "What the hub does not do", each with what the toolkit can do. An empty field of section 7 keeps its default, unless the data show that it matters. Where an analysis departs from what the toolkit is built and tested for, the toolkit refuses or warns with a message that names the question, and the analysis chat does not work around it (section 7). Three choices need an explanation when the chat asks them:
- **The minimum stratum size (`settings.minn`, 10).** A stratum with fewer individuals is left out of the measures that give every stratum the same weight (VPC\*, coAUC\*, coAUC\*EAR, the EAR of the areas, the size-standardised decomposition with CCI, G and CMI), by the rule of the engine, and keeps its own share and its place in every measure that counts individuals (the crude shares, the crude VPC, the coAUC, the classification of Question 6). `minn: 1` puts every stratum in every measure, at the cost of binomial noise; merging categories is the other option. An area in which no stratum reaches minn, or a stratum that reaches it in no area, stops the build with this question.
- **The conversion of a benchmark.** A benchmark applies to the analysed case, where a higher share is worse, and is met at or below it. A benchmark stated for the published direction is converted: at least 80% completed within 90 days is at most 20% long waits. The spec records both (`outcomes[].benchmark.published`), and the analysis log the conversion.
- **The direction of an outcome.** The toolkit words its reports for a share where a higher share is worse (the high-risk strata, the false negatives). Where a higher published share is better, the unfavourable case is analysed instead (the waiting-time study counts waits over 90 days in place of the published share within 90 days). An outcome whose direction is not a judgement, as the choice of a private general practitioner, is still worded so, and the chat tells the user.

**A Swedish report sheet.** With "Swedish" in section 1 of the request, the specification gets `report_language: sv` and the Swedish words of section 4 in an `sv` block beside each English word (`templates/spec_template.yaml`); a missing word is refused with its question. The Swedish words follow the rule of `docs/reporting_rules.md`, section 5: the base form and the indefinite plural, which the sheet uses as they are. The full report, the data report, the analysis log and the keys files stay in English, and the package holds the English sheet beside the Swedish one.

**Stage 1. Intake and structuring.**
- Read the data with its source profile (`python run_analysis.py inspect --data <file> --profile <name or path>` lists the columns and values of a long table or microdata, CSV or Excel; a wide export of the statistical database is read by `stage1`). An export of Socialstyrelsen's statistical database is read with `socialstyrelsen_sdb` by month and with `socialstyrelsen_sdb_year` by year (the period is the year, `periods: ["2025"]`); the index columns are counted from the year row where the profile leaves out `index_columns`. An export without the totals (Alla regioner, Alla kön, Alla åldrar), and with no masked cell, is read with a copy of its profile that sets `margins: {generate: true}`; ask first whether the source can give the totals, since only published totals show units outside the stratum grid. Where no profile of `profiles/` reads the file, draft a profile file with the user: copy the nearest profile of `profiles/` (usually `long_table.yaml`), set its layout (for Excel `format: xlsx`, `sheet` and `header_row`; for CSV `delimiter`, `encoding` and `header_row`) and its codes with their meaning and their source (the publisher's documentation or an answer from the publisher), save it beside the specification, and name it by its path in `source.profile`. The schema of `hub/profile.py` checks it, and a refusal names the field. It is approved with the specification at the STOP of stage 1, locked with its SHA-256, and copied into the package. A profile holds no code, and no script converts the data of an analysis: the profile reads the file as it is published. A profile that proves general is described to Johan as a request, for a build chat to add it to `profiles/`.
- `python run_analysis.py stage1 --spec <spec.yaml> --out <folder>` separates the published margins (aggregate rows) from the stratum rows and keeps them for the checks and the masking handlings, builds the stratum tables in the ESS column schema, and writes the data report and a draft specification `<ID>_spec_draft.yaml` with the published totals as checksums. The data report gives the outcomes, areas, strata and their sizes, periods, checksums against the published totals, masked and missing cells by area and period, the additivity of the published margins, empty strata, strata below the minimum size, and, with more than one period, the anomaly flags for area-periods whose share of the national total of the same period deviates strongly from the median share of the area, with the national series by period.
- **Units outside the stratum grid.** Where the published totals exceed the sum of the strata in area-periods with every cell visible, the build stops at the national reconciliation and names the area-periods and the totals. Ask the user what these units are and where that comes from (for example a sex or an age group that the source does not publish). If they are units outside the published categories, declare them for the outcome in `outcomes[].outside_grid` with `meaning` and `source`, run `stage1` again, and take `n` and `cases` from its draft, as the checksums; the locking requires them. They are then derived where no cell of the area-period is masked, reconciled (published = analysed + masked + outside the grid), and reported by area and period in the data report and the analysis log, and as units that belong to no stratum and are not analysed in the full report and the report sheet. An area-period with a masked cell stops with its question, since the two cannot be told apart.
- Draft the analysis specification `<ID>_spec.yaml`.
- STOP. Johan approves or changes the specification. The approved specification is locked with its SHA-256 before any measure is estimated.

**Stage 2. Analysis.**
- `python run_analysis.py run --spec <spec.yaml> --out <folder>`, with the output folder outside the clone. It checks the toolkit (section 1), locks the specification in the output folder or checks its lock there, and runs the pipeline from the locked specification.
- Every check must pass: the checksums, the identities of the decomposition, the agreement of Python and R to 8 decimals on every point estimate, and the number checks. A failed check stops the run with exit status 1 and is reported. Nothing is corrected by hand.

**Stage 3. Delivery.**
- The run renders the full report and the report sheet from the locked results and checks them (the full report against its keys file, the report sheet with its layout, the figures). The checks must pass before delivery.
- Claude's own observations go only in the section "Analyst notes" of the full report, drafted with keys, rendered with `python -m hub.write_with_keys` and the option `--notes` of the run, and checked with the full report. `templates/HANDOFF.md` gives the commands.
- The decisions taken in the chat (the table "Decisions taken in the chat" of the analysis log: each decision with its source, and each check with its result, no result of the analysis) are written to a file and given to the run with `--decisions <file>`. The run places them below the table of the analysis log, with the SHA-256 of the file in the table, before the package and its `MANIFEST.sha256` are built, so that the packaged log holds them. Nothing is added to the log after the run.
- Build the package, send it with SendUserFile, and add a row to `claude/HUB_registry.md` (section 6). If a folder on Johan's computer is connected, also write the package to `analyses/<ID>/` in that folder.

## 5. The package

`<ID>_package.zip`, built by the run with its own `MANIFEST.sha256`:
1. **Results.** `<ID>_results_locked.json` with every measure the engine prints and every derived quantity of ESS SI-B, with intervals and provenance (SHA-256 of the data, the specification, the engine and the toolkit, and the seed). A long CSV and an Excel overview, both generated from the JSON.
2. **Full report.** `<ID>_full_report.md` and `.docx`, with every number written from a key `{key|spec}`, and its keys file `<ID>_keys.csv` (key, spec, written, section, context). Descriptive statements that depend on a value (bands, largest, smallest, both) are generated by rules in code.
3. **Report sheet.** `<ID>_report_sheet.pdf`, two pages, point estimates only, in English or in Swedish, a Swedish sheet with the English one beside it (`<ID>_report_sheet_en.pdf`). Page 1: the bands of coAUC\* and coAUC, and the shares, one column per outcome. Page 2: the answers to the six questions of the ESS article. Its text is generated by rules in code.
4. **Data report** and the locked specification.
5. **Analysis log** (every step, decision, check and result of the check) and `MANIFEST.sha256` of the package.
6. **Level publication only:** the random-effects comparison, the bootstrap comparison, the full ESS set of figures, and the Stata validation kit (stratum tables and a do-file for an independent check).
7. `HANDOFF.md`: what a writing project needs from the package and how to use the keys there.

**Studies and publication.** Uploaded data and analysis outputs never go to the toolkit repository. Each study that may be published gets its own private repository in the organisation, created by Johan on GitHub (for example one for the waiting times in specialised care, one for the waiting times in primary care). When Johan asks, Claude pushes the analysis package of that study there: specification, data report, the data files whose licence allows redistribution (the others referenced by source and DOI or URL), locked results, keys file, reports and analysis log. The study repository pins the toolkit release that produced the results. At publication Johan makes the study repository public and archives a release with a DOI (for example on Zenodo), and the manuscript cites that DOI and the DOI of the toolkit release. The toolkit repository becomes public by Johan's decision when the first publication that mentions it, the waiting-time study, is submitted or posted as a preprint, and the co-authors agree. `smaihda` has been public since 2026-11-20.

## 6. The row of `claude/HUB_registry.md`

At delivery the analysis chat adds one row to `claude/HUB_registry.md` of the hub project, in its columns: ID, date, source, extract date, licence, SHA-256 of the data, SHA-256 of the specification, hub tag, engine tag, level and status. Nothing else.

No document of the hub project states a result of an analysis: not the registry, not the changelog, not the instructions. Analysis outputs are not written to the hub project or to the toolkit repository.

## 7. A gap

When an analysis needs something that the toolkit cannot do, or meets a defect (a refusal or a warning that names a question the request cannot settle, a wrong sentence in a report, a check that fails for a reason in the toolkit), the analysis chat:
1. stops and records the gap in the analysis log of the analysis;
2. describes it to Johan as the text of a GitHub issue for him to file: what the analysis needed, what the toolkit did, the release and the commit, and the change proposed, with no result of the analysis in it;
3. does not work around it. A build chat records the gap as a request in `docs/build_log.md` ("Requests for later versions"), fixes it on a new branch, and releases it as a patch, or as a minor version when it adds an option or a question, with every test and the golden job passing. The analysis is then run again with the new release, and the analysis log records the rerun.
