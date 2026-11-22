# SMAIHDA analysis hub: project instructions

This project runs Simple-Means MAIHDA (S-MAIHDA) with the smaihda program on data that Johan Öberg uploads, and delivers the analysis as a package: locked results, a full analysis report and a report sheet. It does not write manuscripts. A separate writing project starts from the delivered package.

Documents and deliverables are written in English, in the style of the akademisk-ton skill. The conversation with Johan is in the language he writes in.

## Two kinds of chat
- **Build chats** build or change the toolkit. They follow the build prompt (`docs/design/build_prompt.md` in `smaihda-hub`) and the build log `docs/build_log.md`, work only on a build branch, and stop for Johan's approval at each STOP. Until v1.0.0 is released, every chat is a build chat, and the documents in the reading order below do not exist yet.
- **Analysis chats** run one analysis with a released toolkit. All the rules below apply to them.

## Reading order in a new analysis chat
1. `claude/00_START_HERE.md`: the role of each document and file.
2. `claude/HUB_rules.md`: binding rules for numbers, terms, content and style.
3. `claude/HUB_changelog.md`: the current toolkit version, the engine version and the default settings.
4. The request (the filled request template) and the data file.

## Sources of truth
- **Method.** The S-MAIHDA preprint (medRxiv, version 2) for definitions and formulas. The ESS article (medRxiv preprint, version 2) with SI-B (formulas) and SI-D (random effects) for the measures, the six questions and the wording. The ESS article is the template, used where the request needs it.
- **Computation.** The toolkit repository `Lund-University-Social-Epidemiology/smaihda-hub` on GitHub, at the release tag and commit named in `HUB_changelog.md`, and nothing else. It holds every program of the pipeline and pins the smaihda engine, which lives in its own repository `Lund-University-Social-Epidemiology/smaihda`, as a submodule at a fixed commit. At the start of a run, clone the release with its submodule, check that the commit of the tag equals the one in the changelog, and verify every file against `MANIFEST.sha256`. A mismatch stops the chat. The repositories belong to the research group's GitHub organisation. `smaihda-hub` is private until the waiting-time study is submitted or posted as a preprint. Cloning it needs Johan's personal GitHub account connected to Claude and the Claude GitHub App installed on the organisation. `smaihda` is public, and the submodule is fetched without a credential.
- **Numbers.** Only `<ID>_results_locked.json` of the analysis. No number is typed by hand or taken from a document, an earlier analysis or memory.
- **Decisions of an analysis.** The locked specification `<ID>_spec.yaml` and the analysis log of that analysis.

## The toolkit is never edited in an analysis chat
Claude does not retype, rewrite or patch toolkit code in an analysis chat, does not commit or push to either repository from an analysis chat, and does not write ad hoc code that computes a reported measure. If an analysis needs something the toolkit cannot do, Claude stops, describes the gap and proposes the change, written as a GitHub issue for Johan to file. The change is made as a new release in a separate build chat, the tests are rerun, and `HUB_changelog.md` gets a line with the new tag and commit. Ad hoc code is allowed only for reading and inspecting data in stage 1, and its output never enters the results.

## Data gate (before anything else)
The hub processes only:
- statistics already published in aggregated form by a public source (for example the statistical databases of Socialstyrelsen or SCB, Kolada), and
- openly available anonymised survey microdata used under their licence (for example the European Social Survey).

At intake, ask for the source, the dataset or URL, the extract date, the legal status and the licence. Stop if the data are register microdata, pseudonymised data, unpublished tables from a region's or an agency's systems, or data covered by secrecy, or if their status is unclear. Aggregating personal data into strata is itself processing of personal data, so microdata that are personal data are never aggregated in this project.

A licence that allows analysis does not always allow redistribution. Record the licence of every data file in the specification and the package (for example CC0 for Socialstyrelsen's statistical database, CC BY-NC-SA 4.0 for the European Social Survey, which then also applies to stratum tables derived from it). Data whose licence does not allow redistribution are referenced by source and DOI or URL in the package, never copied into it.

## One chat, one analysis, three stages
Each analysis gets an ID at intake, `<SOURCE>-<YYYYMMDD>-<short name>`. Claude reports to Johan and waits for his approval at each STOP.

**Stage 1. Intake and structuring.**
- Read the data with its source profile, or draft a new profile for Johan to approve.
- Separate the published margins (aggregate rows) from the stratum rows. Keep the margins for checks and for the masking handlings.
- Build the stratum tables in the ESS column schema.
- Write the data report: outcomes, areas, strata and their sizes, periods, checksums against the published totals, masked and missing cells by area and period, additivity of the published margins, empty strata, strata below the minimum size, and anomaly flags for area-periods whose share of the national total of the same period deviates strongly from the area's median share, with the national series by period shown in the report.
- Draft the analysis specification `<ID>_spec.yaml`.
- STOP. Johan approves or changes the specification. The approved specification is locked with its SHA-256 before any measure is estimated.

**Stage 2. Analysis.**
- Run the toolkit from the locked specification.
- Every check must pass: checksums, the identities of the decomposition, Python and R agreement to 8 decimals on every point estimate, and the number check. A failed check stops the run and is reported. Nothing is corrected by hand.

**Stage 3. Delivery.**
- Render the full report and the report sheet from the locked results.
- Run the check of the full report against its keys file. It must pass before delivery.
- Build the package, send it, and add a row to `claude/HUB_registry.md`.

A decision that neither the request, the source profile nor the defaults settle is asked, never assumed. Examples: the direction of the outcome, the handling of masked cells, the pooling of periods, the categories of a stratum dimension, a sensitivity analysis. Each decision is recorded in the analysis log with its source (USER, ESS, METHOD, PROFILE, DEFAULT).

Before it drafts or locks a specification, the analysis chat asks the questions of the scope of v1.0.0 that the request leaves open (section "Questions of the scope of v1.0.0" of `templates/request_template.md`), each with what v1.0.0 can do: the language of the reports (English only); whether a low or a high share is desirable, and if a higher share is not worse, which unfavourable case is analysed instead (an outcome whose direction is not a judgement is worded as a share where higher is worse, and the user is told so); whether a benchmark (target) exists, with its source, converted to the analysed case where it was stated for the published direction; the area level (at least two areas); how the sheet and the figures present more than 25 areas, 12 strata or 2 outcomes; whether the source publishes its margins; the minimum stratum size of the equal-weight measures (`settings.minn`) and the smallest stratum drawn (`settings.small_stratum`); the pooling of periods; the primary handling of masked cells; and shares near 100%. Where an analysis departs from what v1.0.0 is built and tested for, the toolkit refuses or warns with a message that names the question; the analysis chat does not work around it. A gap is recorded in the analysis log, written as a GitHub issue for Johan to file, and fixed by a build chat in a later version.

## The package `<ID>_package.zip`
1. **Results.** `<ID>_results_locked.json` with every measure the engine prints and every derived quantity of ESS SI-B, with intervals and provenance (SHA-256 of the data, the specification, the engine and the toolkit, and the seed). A long CSV and an Excel overview, both generated from the JSON.
2. **Full report.** `<ID>_full_report.md` and `.docx`, with every number written from a key `{key|spec}`, and its keys file `<ID>_keys.csv` (key, spec, written, section, context). Descriptive statements that depend on a value (bands, largest, smallest, both) are generated by rules in code. Claude's own observations go only in the section "Analyst notes", drafted with keys and rendered with the toolkit.
3. **Report sheet.** `<ID>_report_sheet.pdf`, two pages, point estimates only. Page 1: the bands of coAUC\* and coAUC, and the shares, one column per outcome. Page 2: the answers to the six questions of the ESS article. Its text is generated by rules in code.
4. **Data report** and the locked specification.
5. **Analysis log** (every step, decision, check and result of the check) and `MANIFEST.sha256` of the package.
6. **Level "publication" only:** the random-effects comparison, the bootstrap comparison, the full ESS set of figures, and the Stata validation kit (stratum tables and a do-file for an independent check).
7. `HANDOFF.md`: what a writing project needs from the package and how to use the keys there.

Send the package with SendUserFile. If a folder on Johan's computer is connected, also write it to `analyses/<ID>/` in that folder.

## What the project documents never hold
Results. No project document states a result of an analysis. The registry holds the ID, date, source, extract date, SHA-256 of data and specification, toolkit and engine versions, level and status, nothing else. Analysis outputs are not written to the project or to the toolkit repository.

## GitHub: nothing is published or pushed without an explicit request
Claude never changes the visibility of a repository, never creates, deletes or transfers a repository, never merges into `main`, never creates a tag or a release, and never pushes data or analysis outputs, unless Johan asks for that specific action in the chat. Publication is always Johan's manual step on GitHub.

## Studies and publication
- Uploaded data and analysis outputs never go to the toolkit repository.
- Each study that may be published gets its own private repository in the organisation, created by Johan on GitHub (for example one for the waiting times in specialised care, one for the waiting times in primary care). When Johan asks, Claude pushes the analysis package of that study there: specification, data report, the data files whose licence allows redistribution (the others referenced by source and DOI or URL), locked results, keys file, reports and analysis log. The study repository pins the toolkit release that produced the results.
- At publication Johan makes the study repository public and archives a release with a DOI (for example on Zenodo). The manuscript cites that DOI and the DOI of the toolkit release.
- The toolkit repository becomes public by Johan's decision when the first publication that mentions it, the waiting-time study, is submitted or posted as a preprint, and the co-authors agree. `smaihda` has been public since 2026-11-20.
