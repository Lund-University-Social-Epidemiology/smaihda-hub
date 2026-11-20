# Build chat: SMAIHDA hub v1.0.0 on GitHub

Paste this as the first message of a new chat in the hub project (or of a Claude Code session in a clone of the hub repository). Attach the files listed under "Inputs".

---

## Before the chat (Johan)
1. The GitHub organisation of the Unit for Social Epidemiology, `Lund-University-Social-Epidemiology`, exists, with Johan as owner and Juan Merlo invited as the second owner. Only owners can change the visibility of a repository or delete or transfer one. Before publication: Raquel Perez Vicente as a member, and two-factor authentication required for members.
2. Two private repositories exist in the organisation: `smaihda` (the engine), holding only its initial licence commit, and `smaihda-hub` (the pipeline), with the MIT `LICENSE` on `main` and the branch `build/v1.0.0` holding the design documents in `docs/design/`, `LICENSE-docs` (CC BY 4.0 for documentation), a README and the start of the build log.
3. Johan's personal GitHub account is connected to Claude in the claude.ai settings, and the Claude GitHub App is installed on the organisation with access to the two repositories.

## Task
Build version 1.0.0 of the SMAIHDA analysis hub in the two repositories, test it, and write the hub's governing documents. The hub runs S-MAIHDA with the smaihda program on uploaded data and delivers a locked results file, a full analysis report and a report sheet (see the project instructions). This chat builds the machinery. It runs no new analysis.

The pipeline is extracted and generalised from the waiting-times package (VT package v1.9.1) and the ESS package. It is not written from scratch. Every program starts as a copy of its VT or ESS counterpart, changed only where generalisation requires, with a header "Adaptations" that lists each change, as in the ESS-faithful rebuild of the VT package.

Decisions already taken (Johan, with Juan Merlo, 2026-11-20): both repositories in the research group's GitHub organisation `Lund-University-Social-Epidemiology`, private until the first publication that mentions them, the waiting-time study, is submitted or posted as a preprint and the co-authors agree, the engine in its own repository with its licence chosen by its authors, the hub code under the MIT licence and the hub documentation under CC BY 4.0. Creative Commons advises against its licences for software, so CC BY 4.0 covers text, not code.

Report to Johan at each STOP and wait for his approval before the next step.

## Inputs (attached by Johan)
- `VT_SMAIHDA_package_v1.9.1.zip`: the source of the pipeline (SI-1 to SI-8, `results/build_results_VT.py`, `results/VT_results_locked.json`, `manuscript/template/ms_keys.py`, `lib/check_numbers.py`, the report sheet program, `run_all.sh`, the raw extract in `raw/`).
- The complete supplementary material of the S-MAIHDA preprint (medRxiv 10.64898/2026.08.17.26360592, version 2, CC BY 4.0): the smaihda implementations in Stata, Python and R, the programs and the stratum table. Record the version in each program's header. The v1.9.0 copies used by the VT analysis are in the VT package, with their SHA-256 in `VT_results_locked.json`. Keep in the engine repository at least v1.9.0 (the VT reference) and the version to pin if it is later (v1.10.0 adds survey weights).
- The complete supplementary material of the ESS preprint (medRxiv 10.64898/2026.10.20.26366006, version 2, CC BY 4.0): programs, the ESS stratum table and the published outputs (SI-1 to SI-7).
- `VT_tools_for_hub_build_2026-11-20.zip`: `VT_writing_rules.md`, the check `check_manuscript_doc_VT.py` with its planted-error tests, and `write_with_keys_VT.py`, from the waiting-times project.
- ESS SI-B (formulas) and SI-D (random effects), for reading only, from the ESS zip or attached separately. They are not committed.
- "ESS v1.39" in this prompt is the version of the ESS article that the waiting-time study used as its template. The ESS preprint (version 2) is the published version. Use the preprint, and report any difference from v1.39 that affects the measures, the six questions or the golden ESS values.
- Already in the hub project: the S-MAIHDA preprint and the ESS article, for reading only.

## Step 0. Repositories
Attach `Lund-University-Social-Epidemiology/smaihda` and `Lund-University-Social-Epidemiology/smaihda-hub` with push access. Confirm that both are private. In `smaihda-hub`, check out `build/v1.0.0` and continue on it. In `smaihda`, create `build/v1.0.0`. Merge to `main` in both at the release.

Licence files:
- `smaihda-hub`: in place. `LICENSE` (MIT) covers the code, `LICENSE-docs` (CC BY 4.0) the README and `docs/`, and every file under `data/` carries its own licence, given in `data/LICENSES.md`. Keep the README's statement of this up to date.
- `smaihda`: leave the licence file unchanged until Johan reports the authors' decision.

## Step 1. Inventory and mapping (STOP)
1. Unpack the inputs byte for byte. Record the SHA-256 of every input file.
2. List every program and data file of the VT package and the ESS package. For each, propose: copy to the hub as is, generalise (state what), or leave out (state why).
3. List all VT-specific logic to be removed or moved into the VT golden test configuration: the 90-day cut-off, the patient-chosen column and its sensitivity analysis, the record-system changes, child and adolescent psychiatry, the Stockholm footnote, the region and month labels of the extract, the phase prefixes `fv` and `tr`, the manuscript workflow (Claude Docs, BMC format, RIS file).
4. List every data file proposed for the repository with its source and licence: the raw extract of Socialstyrelsen's statistical database (CC0), the ESS stratum table (derived from ESS data under CC BY-NC-SA 4.0, so the table keeps that licence and its attribution), synthetic data (MIT with the code). The golden VT values are results of an unpublished study and stay private with the repository until that study is submitted or posted as a preprint. The golden ESS values are published in the ESS preprint.
5. Propose the engine version to pin and how the golden tests handle a version different from v1.9.0.

STOP: Johan approves the mapping.

## Step 2a. The engine repository `smaihda`
- One commit per supplied version, files as byte copies, each tagged with its version (`v1.9.0`, `v1.10.0`). The history then shows exactly what changed between versions.
- `README.md`: what smaihda is, the authors, the programs and their languages, how to cite (the S-MAIHDA preprint with its DOI once verified), and that the licence is under review by the authors.
- `CITATION.cff` with the authors as Johan supplies them.
- The CC BY 4.0 `LICENSE` stays until Juan Merlo, Raquel Perez Vicente and Johan have chosen a licence. Before publication they are asked to choose a software licence (for example MIT or Apache-2.0), since Creative Commons advises against CC licences for software.

## Step 2b. The hub repository `smaihda-hub`
Target structure (adjust if the mapping shows a better split, and say why):

```
smaihda-hub/
  README.md                what the hub is, how to run it from the command line without Claude, how to reproduce a published study from its study repository, how to cite, statement on AI use with a link to docs/build_log.md
  LICENSE                  MIT for the code, copyright line as Johan set it
  LICENSE-docs             CC BY 4.0 for the README and docs/
  CITATION.cff, .zenodo.json, CHANGELOG.md, VERSION, MANIFEST.sha256, KEYS.md (generated)
  .github/workflows/       tests.yml: fast tests on every push, the golden tests on every tag
  engine/                  git submodule: Lund-University-Social-Epidemiology/smaihda at the pinned tag
  setup.sh                 installs R and lme4 if absent, records Python, R, lme4 and package versions
  run_analysis.py          command line, no Claude needed: `stage1` (data file and profile to data report and draft spec), `run` (locked spec to results, reports and package)
  profiles/                source profiles (YAML)
    socialstyrelsen_sdb.yaml   wide export of Socialstyrelsen's statistical database
    long_table.yaml            generic long aggregated table
    microdata_csv.yaml         open survey microdata, optional weight variable
  hub/
    ingest.py              readers, label normalisation (hyphen and en dash in age bands), margins kept apart
    build_strata.py        stratum tables in the ESS column schema, build checks, data report
    spec.py                schema and validation of <ID>_spec.yaml, locking with SHA-256
    run_engine.py          Python engine per outcome (SI-2), coAUC*EAR from the engine, SI-2b as check
    r_twin/                R engine and the comparison to 8 decimals (SI-4, SI-4c)
    derived.py             the derived quantities of SI-B (SI-2c)
    sensitivity.py         masking handlings H2 to H6 and sensitivity analyses defined in the spec (SI-3)
    re_compare.R           random-effects comparison (SI-4b), level publication
    bootstrap_compare.py   SI-5, level publication
    build_results.py       <ID>_results_locked.json, long CSV, Excel overview
    keys.py                {key|spec} syntax and render(), from ms_keys.py
    write_with_keys.py     renders a passage written with keys and appends its rows to the keys file
    report_full.py         full report from the template, Markdown and docx
    report_sheet.py        the two-page report sheet
    figures/               the ESS figures (SI-6), generalised
    check_numbers.py       number check of tables, captions and the report sheet (lib/check_numbers.py)
    check_report.py        check of a text against the locked file and the keys file
    stata_kit.py           stratum tables and a do-file for an independent Stata validation
  templates/               full_report, report_sheet, spec_template.yaml, analysis_log.md, HANDOFF.md, request template
  data/                    golden and synthetic test data, with LICENSES.md (source, licence, attribution per file)
  tests/                   golden_vt/, golden_ess/, synthetic/, planted errors, run_tests.sh
  docs/                    build_log.md, how the hub works, the key catalogue
```

`.gitignore` excludes analysis outputs, uploads and anything under `analyses/`. No analysis output is ever committed.

### Specification `<ID>_spec.yaml`
One file defines an analysis. Fields at least:
- `id`, `purpose`, `level` (standard or publication), `report_language` (en or sv)
- `source`: profile, dataset, URL, extract date, legal status, licence, files with SHA-256
- `outcomes`: for each, an alias of 2 to 3 lower-case letters (the key prefix), label, filter, case (numerator), denominator, and the direction in words. Outcomes are analysed apart and never pooled.
- `area`: variable, label (region, country, municipality) with plural, categories to keep, margin labels
- `sociodemographic`: dimensions in order, each with categories in order and margin labels. The order of dimensions and categories defines `strata_sociodem_id`, so that the VT golden test reproduces the VT coding (men 1 to 6, women 7 to 12) and the cell order of the bootstrap.
- `period`: variable, periods included, pooled (true)
- `settings`: minn 10, B 2000, seed 2026, within-context bootstrap, recentred and truncated percentile intervals, classification threshold at the crude overall share (the defaults of ESS v1.39 and VT S2, S6)
- `masking`: primary handling (complete case) and the sensitivity handlings
- `sensitivity_extra`: analyses defined by the request, each as a transformation of numerator and denominator stated in the spec
- `design_constants`: numbers that the text may write without a key, with their meaning (for example 90 for a statutory waiting-time limit)
- `figures`: colour group of areas and example areas, optional
- `toolkit`: repository, tag and commit, engine tag and commit (filled in at locking)

### Source profile
States how a source is read: layout (wide or long), header rows, index columns, the measure columns and their order, codes for masked and not reported cells with their meaning and its source, margin labels, label normalisation, licence. The Socialstyrelsen profile records that "X" marks values masked for confidentiality (small cells and cells from which they could be derived) and "--" a region-month with missing data, confirmed by Socialstyrelsen on 2026-11-06, and that the statistical database is published under CC0.

### Data report (stage 1)
Per outcome: total contacts and cases, K occupied of the full area by stratum grid, periods per area, checksums against the published totals, masked and not reported cells by area and period, masked contacts per area-period derived from the margins, additivity of the margins where every cell is visible, empty strata after masking, strata below minn, the smallest stratum. Anomaly flags: an area-period whose denominator falls below 50% or above 200% of the area's median over the included periods (thresholds in the defaults, configurable). Flags are reported, never acted on.

### Key catalogue
Start from the keys of `VT_results_locked.json` and `ms_keys.py`. Replace the phase prefixes by the outcome alias of the spec, and the area-specific names by generic ones. Remove keys that only the VT analysis has. `KEYS.md` is generated from the code and lists, for each key: pattern, definition, formula reference (SI-B section or engine output label), the program that computes it, and the formats of its specs. The report templates and the report sheet use only catalogue keys. The catalogue is the interface to the writing projects, so a key keeps its name across releases. A renamed or removed key is a major version.

### Full report
Rendered from the template and the locked file. Sections:
1. Analysis summary: ID, purpose, source, extract date, licence, toolkit and engine tags and commits, level.
2. Data and strata: from the data report.
3. Methods: settings and definitions, with references to the preprint and ESS v1.39 by section.
4. Results by the six questions of ESS v1.39, per outcome, with the measures ESS uses for each question and their intervals. Take the mapping of measures to questions from ESS v1.39 and the VT report sheet. The draft mapping below is to be checked against them, not used as a source:
   - Q1 and Q2 (specific contextual effects): crude shares, p\*, area EAR, stratum ARD, the shared stratum ARD component (δ), the stratum ARD modification component (γ), the stratum with the largest mean squared γ, the count of modifications beyond 1.96 SE
   - Q3 and Q4 (general contextual effects): coAUC\*, VPC\*, coAUC\*EAR, CCI, G, CMI
   - Q5 and Q6 (discriminatory accuracy): coAUC, true and false positives at the threshold, cases outside the high-risk strata
5. Sensitivity analyses.
6. Checks and their results.
7. Tables in the structure of ESS Tables 1 to 6, and the figures.
8. Analyst notes: empty in the template, filled by Claude with keys in stage 3.
9. Provenance.

Descriptive statements that depend on a value (bands, largest, smallest, both, higher) are generated by rules in code from the locked file. Bands of coAUC\* and coAUC follow Merlo, Wagner and Leckie (absent, very small, small, moderate, large, very large) and are stated as an approximate guide.

### Report sheet
Two pages, point estimates only, one column per outcome (at most 3, otherwise one sheet per group of outcomes). Page 1: the bands of coAUC\* and coAUC, and the shares. Page 2: the answers to Q1 to Q6, following the split of Q1 and Q2 in ESS v1.39. Q2 names the sociodemographic stratum with the largest mean squared modification component. All text is generated by rules in code. Start from the VT report sheet program and keep its layout.

## Step 3. Tests (STOP)
All tests run with `tests/run_tests.sh`, write `TEST_REPORT.md`, and run in GitHub Actions (fast tests on every push, the golden tests on every tag).
1. **Golden VT.** From the raw extract of 17 September 2026 and a VT spec, the hub reproduces every scalar of `VT_results_locked.json` (v1.9.1) of the main analysis and of the masking handlings H2 to H6: point estimates identical, interval limits identical at the same engine version and seed. The patient-chosen sensitivity analysis is out of scope (withdrawn in VT, rerun pending). The data report must flag the region-months of the record-system changes that Socialstyrelsen confirmed (Södermanland September 2025, Blekinge treatment February and March 2026).
2. **Golden ESS.** On the ESS stratum table the derived measures reproduce the 78 published ESS numbers that `SI-2c_ESS_validation.txt` reproduces.
3. **Engine version.** If the pinned engine is not v1.9.0, run the golden VT case under both tags of the engine repository and report every changed value, in the manner of `diff_versions_VT.py`. A change at the printed precision stops the release for Johan to decide. If the ESS package has weighted inputs, add a golden test of the weighting path. Otherwise the changelog marks it untested.
4. **Python and R** agree to 8 decimals on every point estimate in the golden cases.
5. **Known structure.** Synthetic data with large strata: (a) the same proportion in every cell gives coAUC\* and coAUC near 50 and VPC\* near 0 after the noise correction, (b) proportions that are the sum of an area term and a stratum term give a CMI near 0, (c) modification placed in named strata gives those strata the largest γ. Tolerances are set before the run and stated in the report.
6. **Second structure.** A long table with a different number of areas and 3 sociodemographic dimensions, and synthetic microdata that aggregate to a known stratum table, run end to end.
7. **Planted errors.** The 13 tests of the VT check, adapted, plus a typed number in the report sheet, a key missing from the catalogue, a spec changed after locking, a file that fails the manifest, and an engine commit that differs from the pinned one. Each must be caught.
8. **Without Claude.** In a clean environment, the commands in the README alone (clone with the submodule, `bash setup.sh`, then `python run_analysis.py run --spec tests/golden_vt/spec.yaml --out <folder>`) reproduce the golden VT results file, the full report and the report sheet. The GitHub Actions run of the golden tests is the standing proof, since no Claude takes part in it. The README documents these commands, the format of the specification, and how to reproduce a published study from the specification and data in its study repository.

STOP: Johan reads `TEST_REPORT.md` and the Actions run.

## Step 4. Reports on the golden VT case (STOP)
Render the full report and the report sheet for the golden VT case. Run `check_report.py` and `check_numbers.py`: 0 failures. Johan compares the report sheet with the VT report sheet. The rendered files are sent to Johan and not committed.

STOP: Johan approves the layout and the wording rules.

## Step 5. Release and the hub's documents
1. Merge `build/v1.0.0` into `main` in both repositories. Tag the hub `v1.0.0`. Create a GitHub release with `MANIFEST.sha256`, `KEYS.md` and `TEST_REPORT.md` attached. The repositories stay private.
2. Write these project documents in the hub project:
   - `claude/00_START_HERE.md`: reading order, the role of each document, the two repositories with their URLs, and how a chat clones the pinned release.
   - `claude/HUB_rules.md`: the rules for numbers, terms, content and style, generalised from `VT_writing_rules.md` §1 to §4. Keep the rules about the method and the keys. Leave out the rules that belong to the waiting-time study or to BMC. Terms use the area label of the spec (region EAR, country EAR). The allow-list takes 95, 1.96, 50 and 100, plus the design constants of the spec. List what was left out and why at the end.
   - `claude/HUB_changelog.md`: hub tag and commit, engine tag and commit, default settings, the test results in one line each, untested paths.
   - `claude/HUB_registry.md`: header row only (ID, date, source, extract date, licence, SHA-256 of data and spec, hub and engine tags, level, status).
   - `claude/HUB_request_template.md`: the request template.
3. Commit the build log to `docs/build_log.md`: every step, decision with its source (USER, VT, ESS, METHOD) and check with its result.

## Going public (later, by Johan's decision)
A checklist in `docs/publication_checklist.md`, to be worked through before either repository becomes public:
- The waiting-time study, the first publication that mentions the repositories, is submitted or posted as a preprint. The S-MAIHDA and ESS preprints are already public (version 2 of each, CC BY 4.0), and the golden ESS values agree with the ESS preprint.
- Juan Merlo and Raquel Perez Vicente agree, and the engine repository has the licence they chose.
- Every data file has its source, licence and attribution in `data/LICENSES.md`, and no file holds personal data.
- README, CITATION.cff and `.zenodo.json` are complete, and the AI-use statement matches the build log.
- The Zenodo GitHub integration is switched on before the first public release, so that the release gets a DOI.

## Rules for this chat
- Numbers in documents and reports come from a locked results file through keys. Documents of the project hold no results.
- No program computes a measure in a way that differs from the engine or SI-B. Where the VT or ESS program and the formula disagree, report it and stop.
- Commit at each STOP with a message that names the step, on `build/v1.0.0` only. Never commit analysis outputs, the ESS supplementary PDFs, or data whose licence does not allow redistribution.
- Never change the visibility of a repository, create, delete or transfer a repository, merge into `main`, or create a tag or a release unless Johan asks for that action in the chat. The version tags of the engine repository (step 2a) wait for his go after the step 1 STOP, and the release in step 5 for his explicit go.
- If the build continues in a new chat, the branch `build/v1.0.0` and `docs/build_log.md` hold the state. The new chat reads the build log first and resumes at the first step that is not marked done.
- The ESS stratum table is recorded in `data/LICENSES.md` with both its sources: published with the ESS preprint under CC BY 4.0, and derived from ESS data licensed CC BY-NC-SA 4.0, whose terms (attribution, non-commercial, share-alike) it carries.
- Unclear choices are asked, not assumed.
