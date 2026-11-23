> Superseded. This prompt (version 2.3) built v1.0.0 and is kept as history. Build chats follow `docs/maintenance/build_prompt.md` from v1.0.1 on.

# Build chat: SMAIHDA hub v1.0.0 on GitHub

Version 2.3 (2026-11-20): version 2, revised after the first build chat stopped at step 1; 2.1 adds decisions 8 and 9 of the step 1 STOP of the second build chat (the anomaly rule, the expected flags, the item on child and adolescent psychiatry removed); 2.2 makes Johan perform every merge, tag and release on GitHub himself, with Claude preparing them (step 5 and the rules), and has each build chat end by committing the state and writing the next step in the build log; 2.3 records that `smaihda` is public since 2026-11-20 with its releases v1.9.0 and v1.10.0 archived on Zenodo, so that the engine is fetched without a credential and cited with its DOIs, and puts the release notes of the hub in a file of their own. The decisions of that STOP are recorded in `docs/build_log.md` and `docs/design/step1_mapping.md`, section 12. Paste this as the first message of a new chat in the hub project. Attach the files listed under "Inputs" that are not project files.

---

## Permission given with this prompt
I, Johan, allow you to attach `Lund-University-Social-Epidemiology/smaihda-hub` with push access in this chat. You commit on `build/v1.0.0` only. `Lund-University-Social-Epidemiology/smaihda` is public and its releases are done, so it is read without attaching it. A change to the engine is a new release, prepared in a build chat that asks for push access to `smaihda` first. I perform every merge into `main`, every tag and every release myself, in the GitHub web interface: the merges through pull requests, the tags through releases. You prepare them (Johan, 2026-11-20).

## Situation
1. The GitHub organisation of the Unit for Social Epidemiology, `Lund-University-Social-Epidemiology`, exists, with Johan as owner and Juan Merlo invited as the second owner. Only owners can change the visibility of a repository or delete or transfer one. Before publication: Raquel Perez Vicente as a member, and two-factor authentication required for members.
2. Two repositories exist in the organisation:
   - `smaihda` (the engine): public since 2026-11-20 (Johan). `main` holds the merged `build/v1.0.0` (pull request #1, merge commit). The releases `v1.9.0` (commit `6daa022`) and `v1.10.0` (commit `1ec2dc4`) are archived on Zenodo: concept DOI 10.5281/zenodo.24404837 (all versions), v1.9.0 10.5281/zenodo.24404838, v1.10.0 10.5281/zenodo.24404839. Anyone, GitHub Actions and the analysis chats included, fetches it without a credential, so no token or repository secret is needed for the submodule.
   - `smaihda-hub` (the pipeline): private. The branch `build/v1.0.0` with the design documents in `docs/design/`, `LICENSE` (MIT for the code), `LICENSE-docs` (the full CC BY 4.0 legal code for the README and `docs/`), a README and the build log.
3. Johan's personal GitHub account is connected to Claude, and the Claude GitHub App is installed on the organisation with access to both repositories.
4. A first build chat stopped at step 1 because the VT package was missing. It committed nothing. Its findings and Johan's answers are built into this version.

## Task
Build version 1.0.0 of the SMAIHDA analysis hub in the two repositories, test it, and write the hub's governing documents. The hub runs S-MAIHDA with the smaihda program on uploaded data and delivers a locked results file, a full analysis report and a report sheet (see the project instructions). This chat builds the machinery. It runs no new analysis.

The pipeline is extracted and generalised from the waiting-times package (VT package v1.9.1) and the ESS package. It is not written from scratch. Every program starts as a copy of its VT or ESS counterpart, changed only where generalisation requires, with a header "Adaptations" that lists each change, as in the ESS-faithful rebuild of the VT package.

Decisions already taken (Johan, with Juan Merlo, 2026-11-20): both repositories in the organisation, private until the first publication that mentions them, the waiting-time study, is submitted or posted as a preprint and the co-authors agree. Johan made `smaihda` public on 2026-11-20, after its releases, since it holds only versions already published with the two preprints; `smaihda-hub` stays private until then. The engine is cited with the S-MAIHDA preprint and the Zenodo DOI of the version used (v1.10.0: 10.5281/zenodo.24404839). The engine lives in its own repository under CC BY 4.0, the licence under which its authors published it with both preprints. The hub code is under the MIT licence and the hub documentation under CC BY 4.0. The licence files are final (Johan, 2026-11-20).

Report to Johan at each STOP and wait for his approval before the next step.

## Inputs
| Input | Where | Content and notes |
|---|---|---|
| `VT_SMAIHDA_package_v1.9.1_for_hub.zip` | Project file of the hub project, replacing any earlier VT zip there | The source of the pipeline. Read its `HUB_BUILD_NOTES.md` first: what was removed from v1.9 (draft 1 and the retired template workflow), the checks done on 2026-11-20 (all SHA-256 recorded in the locked file match, the raw extract is identical to the waiting-time project's file), the known state (withdrawn patient-chosen sensitivity analysis, pending-validation flags that are out of date, the report sheet prototype's footnote) and the map from VT components to hub modules. It holds SI-1 to SI-8, `results/build_results_VT.py`, `results/VT_results_locked.json`, `results/diff_versions_VT.py`, `manuscript/template/ms_keys.py`, `lib/check_numbers.py`, `lib/vtfmt.py`, the report sheet program and its check in `manuscript/report_sheet/`, `tables/`, `review/make_review_VT.py`, `run_all.sh`, the raw extract in `raw/`, `SI-2c_ESS_validation.txt` (against ESS v1.23), `SI-2d_ESS_engine_check.py`, `hub_extras/RPV_rebuild_check_reconstructed.do` and `MANIFEST.sha256` |
| Supplementary material of the S-MAIHDA preprint | Attached | medRxiv 10.64898/2026.08.17.26360592, version 2, CC BY 4.0. Engine v1.9.0 in Stata, Python and R, the programs, and the Malmö stratum table (S5 File) |
| Supplementary material of the ESS preprint | Attached | medRxiv 10.64898/2026.10.20.26366006, version 2, CC BY 4.0. Engine v1.10.0 and the programs SI-1 to SI-7. The ESS stratum table is not included: the README of SI-7 says it was left out because ESS data are licensed CC BY-NC-SA 4.0, and that users rebuild it from the ESS files with the SI-7 program |
| The ESS stratum table, `ESS_tabla_estratos_n_casos.csv` | Project file of the hub project | From `SI-7_Data/` of the complete ESS package used for the VT rebuild in October 2026 (the folder `ess_orig` next to the VT package, which the VT programs read). It stays a project file, so that later build chats can run the golden ESS test. Never committed |
| `VT_tools_for_hub_build_2026-11-20.zip` | Attached | `VT_writing_rules.md`, `check_manuscript_doc_VT.py` with its planted-error tests, `write_with_keys_VT.py`. Carried over through a chat, so they are sources for generalisation, not byte-exact references |
| ESS v1.39 (`Article_ESS_S-MAIHDA_v1.39.pdf`) | Attached or project file | The version of the ESS article that the waiting-time study used as its template |
| ESS SI-B (formulas) and SI-D (random effects) | ESS supplement, or attached | For reading only. Not committed |
| The S-MAIHDA preprint and the ESS preprint (PDF) | Project files | For reading only |

"ESS v1.39" in this prompt is the version that the waiting-time study used. The ESS preprint (version 2) is the published version. Use the preprint, and report any difference from v1.39 that affects the measures, the six questions or the golden ESS values.

## Step 0. Environment and repositories
1. Install R and lme4 if absent (`apt-get install -y r-base-core r-cran-lme4`, as in the VT analysis), and record the versions of Python, R, lme4 and the Python packages.
2. Attach `smaihda-hub` with push access (permission above) and confirm that it is private; check out `build/v1.0.0` and continue on it. Clone with `--recurse-submodules`: the submodule `engine/` is fetched from the public `smaihda` without a credential. `smaihda` is not attached.
3. Licence files are in place and final in both repositories (Johan, 2026-11-20). Do not change them:
   - `smaihda`: `LICENSE`, CC BY 4.0.
   - `smaihda-hub`: `LICENSE` (MIT, "The smaihda-hub authors (see CITATION.cff)") covers the code, `LICENSE-docs` (CC BY 4.0) the README and `docs/`, and every file under `data/` carries its own licence, given in `data/LICENSES.md`. Keep the README's statement of this up to date.

## Step 1. Inventory and mapping (STOP)
1. Unpack the inputs byte for byte. Record the SHA-256 of every input file.
2. Verify the VT package against its `MANIFEST.sha256`. List every program and data file of the VT package, the ESS package and the S-MAIHDA supplement. For each, propose: copy to the hub as is, generalise (state what), or leave out (state why).
3. Compare the v1.9.0 engine copies of the VT package with the v1.9.0 files of the S-MAIHDA supplement (byte for byte after normalising line endings), and the SHA-256 of the VT copies with those recorded in `VT_results_locked.json`. Report every difference.
4. List all VT-specific logic to be removed or moved into the VT golden test configuration: the 90-day cut-off, the patient-chosen column and its sensitivity analysis, the record-system changes, the Stockholm footnote, the region and month labels of the extract, the phase prefixes `fv` and `tr`, the manuscript workflow (Claude Docs, BMC format, RIS file).
5. List every data file proposed for the repository with its source and licence:
   - the raw extract of Socialstyrelsen's statistical database (CC0): committed
   - the Malmö stratum table of the S-MAIHDA preprint (CC BY 4.0, with attribution): committed
   - synthetic data (MIT with the code): committed
   - the ESS stratum table: never committed, in any form (Johan, 2026-11-20)
   - the golden VT values: results of an unpublished study, committed to the private repository and public only when that study is submitted or posted as a preprint
6. Engine version: pin v1.10.0 provided the golden VT case gives identical results under v1.9.0 and v1.10.0 in both Python and R (Johan, 2026-11-20). The first build chat found the two Python engines identical on the Malmö table, apart from the version line.

STOP: Johan approves the mapping and the version tags of the engine repository, which he creates in step 5.

## Step 2a. The engine repository `smaihda`
- Folders `stata/`, `python/` and `r/` (Johan, 2026-11-20).
- One commit per published version, each mirroring exactly the files published with that version: v1.9.0 from the S-MAIHDA supplement, v1.10.0 from the ESS supplement. The v1.10.0 commit therefore drops the v1.9.0 `.pkg` and test do-file, which v1.10.0 was published without. Each commit gets its version tag (`v1.9.0`, `v1.10.0`), created by Johan as a release in step 5 on the commit recorded in the build log.
- `README.md`: what smaihda is, the authors, the programs and their languages, how to install each version, how to cite (the S-MAIHDA preprint with its DOI), and that it is licensed under CC BY 4.0, as its published versions are, with attribution to its authors and the two preprints.
- `CITATION.cff` with the authors as Johan supplies them.

## Step 2b. The hub repository `smaihda-hub`
Target structure (adjust if the mapping shows a better split, and say why):

```
smaihda-hub/
  README.md                what the hub is, how to run it from the command line without Claude, how to reproduce a published study from its study repository, how to cite, statement on AI use with a link to docs/build_log.md
  LICENSE                  MIT for the code (in place, final)
  LICENSE-docs             CC BY 4.0 for the README and docs/ (in place, final)
  CITATION.cff, .zenodo.json, CHANGELOG.md, VERSION, MANIFEST.sha256, KEYS.md (generated)
  .github/workflows/       tests.yml: fast tests on every push, the golden tests on every tag
  engine/                  git submodule: Lund-University-Social-Epidemiology/smaihda (public) at the pinned tag, fetched without a credential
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
  data/                    the VT raw extract, the Malmö table, synthetic data, and LICENSES.md (source, licence, attribution per file). How to rebuild the ESS stratum table with the SI-7 program
  tests/                   golden_vt/, golden_ess/ (no data), golden_malmo/, synthetic/, planted errors, run_tests.sh
  docs/                    build_log.md, how the hub works, the key catalogue
```

`.gitignore` excludes analysis outputs, uploads, anything under `analyses/`, and any file named like the ESS stratum table. No analysis output is ever committed.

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
Per outcome: total contacts and cases, K occupied of the full area by stratum grid, periods per area, checksums against the published totals, masked and not reported cells by area and period, masked contacts per area-period derived from the margins, additivity of the margins where every cell is visible, empty strata after masking, strata below minn, the smallest stratum. Anomaly flags: an area-period whose share of the national total of the same period falls below 50% or above 200% of the area's median share over the included periods (thresholds in the defaults, configurable). The share removes a change that all areas share, such as the summer low, which a comparison with the area's own median would flag in most areas (Johan, 2026-11-20). The data report also shows the national series by period, so that a change that hits all areas at once stays visible. Flags are reported, never acted on.

### Key catalogue
Start from the keys of `VT_results_locked.json` and `ms_keys.py`. Replace the phase prefixes by the outcome alias of the spec, and the area-specific names by generic ones. Remove keys that only the VT analysis has. `KEYS.md` is generated from the code and lists, for each key: pattern, definition, formula reference (SI-B section or engine output label), the program that computes it, and the formats of its specs. The report templates and the report sheet use only catalogue keys. The catalogue is the interface to the writing projects, so a key keeps its name across releases. A renamed or removed key is a major version.

### Full report
Rendered from the template and the locked file. Sections:
1. Analysis summary: ID, purpose, source, extract date, licence, toolkit and engine tags and commits, level.
2. Data and strata: from the data report.
3. Methods: settings and definitions, with references to the S-MAIHDA preprint and the ESS preprint by section.
4. Results by the six questions of the ESS article, per outcome, with the measures the ESS article uses for each question and their intervals. Take the mapping of measures to questions from the ESS preprint and the VT report sheet. The draft mapping below is to be checked against them, not used as a source:
   - Q1 and Q2 (specific contextual effects): crude shares, p\*, area EAR, stratum ARD, the shared stratum ARD component (δ), the stratum ARD modification component (γ), the stratum with the largest mean squared γ, the count of modifications beyond 1.96 SE
   - Q3 and Q4 (general contextual effects): coAUC\*, VPC\*, coAUC\*EAR, CCI, G, CMI
   - Q5 and Q6 (discriminatory accuracy): coAUC, true and false positives at the threshold, cases outside the high-risk strata
5. Sensitivity analyses.
6. Checks and their results.
7. Tables in the structure of ESS Tables 1 to 6, and the figures.
8. Analyst notes: empty in the template, filled by Claude with keys in stage 3.
9. Provenance.

Descriptive statements that depend on a value (bands, largest, smallest, both, higher) are generated by rules in code from the locked file. Bands of coAUC\* and coAUC follow Table 1 of the S-MAIHDA preprint (after Merlo, Wagner and Leckie 2019: absent, very small, small, moderate, large, very large) and are stated as an approximate guide.

### Report sheet
Two pages, point estimates only, one column per outcome (at most 3, otherwise one sheet per group of outcomes). Page 1: the bands of coAUC\* and coAUC, and the shares. Page 2: the answers to Q1 to Q6, following the split of Q1 and Q2 in the ESS article. Q2 names the sociodemographic stratum with the largest mean squared modification component. All text is generated by rules in code. Start from the VT report sheet program and keep its layout.

## Step 3. Tests (STOP)
All tests run with `tests/run_tests.sh` and write `TEST_REPORT.md`. GitHub Actions runs the fast tests on every push and the golden tests on every tag.
1. **Golden VT.** From the raw extract of 17 September 2026 and a VT spec, the hub reproduces every scalar of `VT_results_locked.json` (v1.9.1) of the main analysis and of the masking handlings H2 to H6: point estimates identical, interval limits identical at the same engine version and seed. The patient-chosen sensitivity analysis is out of scope (withdrawn in VT, rerun pending). The data report must flag the region-months of the record-system changes that Socialstyrelsen confirmed: Södermanland September 2025 in both phases (the change was confirmed for the region, and the extract shows the drop in both), and Blekinge treatment February and March 2026 (Johan, 2026-11-20).
2. **Golden ESS.** The table is read from a path given at run time (for example the environment variable `SMAIHDA_ESS_TABLE`). Where it is given: (a) the ESS programs of the ESS supplement, run with the pinned engine, reproduce the outputs published in the ESS supplement, line by line as `SI-2d_ESS_engine_check.py` does, and (b) the derived measures reproduce the numbers of the ESS preprint text. `SI-2c_ESS_validation.txt` checked 78 numbers against ESS v1.23, so it is the starting point, and every number that differs between v1.23 and the preprint is listed with its reason. Where it is not, as in GitHub Actions, the test is skipped and the report states why: the table is derived from ESS data licensed CC BY-NC-SA 4.0, the ESS authors did not publish it, and it can be rebuilt from the ESS files with the SI-7 program. If Johan cannot supply the table, the test is marked untested.
3. **Golden Malmö.** On the Malmö stratum table of the S-MAIHDA preprint, the hub reproduces the outputs published with it. If none are published, the v1.9.0 and v1.10.0 engines must agree on it in Python and R, and the output is stored as the reference. This test runs in GitHub Actions.
4. **Engine version.** Run the golden VT and Malmö cases under both tags of the engine repository, in Python and R, and report every changed value, in the manner of `diff_versions_VT.py`. A change at the printed precision stops the release for Johan to decide. The weighting path of v1.10.0 is tested only if weighted inputs exist that may be used. Otherwise the changelog marks it untested.
5. **Python and R** agree to 8 decimals on every point estimate in the golden cases.
6. **Known structure.** Synthetic data with large strata: (a) the same proportion in every cell gives coAUC\* and coAUC near 50 and VPC\* near 0 after the noise correction, (b) proportions that are the sum of an area term and a stratum term give a CMI near 0, (c) modification placed in named strata gives those strata the largest γ. Tolerances are set before the run and stated in the report.
7. **Second structure.** A long table with a different number of areas and 3 sociodemographic dimensions, and synthetic microdata that aggregate to a known stratum table, run end to end.
8. **Planted errors.** The 13 tests of the VT check, adapted, plus a typed number in the report sheet, a key missing from the catalogue, a spec changed after locking, a file that fails the manifest, and an engine commit that differs from the pinned one. Each must be caught.
9. **Without Claude.** In a clean environment, the commands in the README alone (clone with the submodule, `bash setup.sh`, then `python run_analysis.py run --spec tests/golden_vt/spec.yaml --out <folder>`) reproduce the golden VT results file, the full report and the report sheet. The GitHub Actions run of the golden tests is the standing proof, since no Claude takes part in it. The workflow checks out the submodule with no token or repository secret, since `smaihda` is public. The README documents these commands, the format of the specification, and how to reproduce a published study from the specification and data in its study repository.

STOP: Johan reads `TEST_REPORT.md` and the Actions run.

## Step 4. Reports on the golden VT case (STOP)
Render the full report and the report sheet for the golden VT case. Run `check_report.py` and `check_numbers.py`: 0 failures. Johan compares the report sheet with the VT report sheet. The rendered files are sent to Johan and not committed.

STOP: Johan approves the layout and the wording rules.

## Step 5. Release and the hub's documents
1. Claude prepares, Johan performs in the GitHub web interface (Johan, 2026-11-20):
   - Pull requests `build/v1.0.0` → `main` in both repositories, created by Claude as drafts where the session allows, otherwise given to Johan as title and description. Johan merges them with a merge commit, so that the tagged commits and the engine commit pinned by the submodule keep their SHA in the history of `main`.
   - The releases, created by Johan from `docs/design/release_checklist.md`, which gives the exact commit, tag name and title of each: `smaihda` `v1.9.0` and `v1.10.0` (done 2026-11-20), and `smaihda-hub` `v1.0.0` on the tested commit, with `MANIFEST.sha256`, `KEYS.md` and `TEST_REPORT.md` attached. The release notes of `smaihda-hub` v1.0.0 are the file `docs/design/release_notes_v1.0.0.md`, which holds the notes and nothing else, so that its whole content is pasted. Claude fills in the hub's commit and notes when the tests pass, and checks that the file holds no placeholder before Johan publishes.
   - After Johan's merges and releases, Claude checks that each tag points to the commit of the checklist, that `main` contains every tagged commit, that each release's notes equal the text prepared for it, and, where Zenodo archives the release, that the archive holds the files of the tag, and records the result in the build log. `smaihda-hub` stays private.
2. Write these project documents in the hub project:
   - `claude/00_START_HERE.md`: reading order, the role of each document, the two repositories with their URLs, and how a chat clones the pinned release.
   - `claude/HUB_rules.md`: the rules for numbers, terms, content and style, generalised from `VT_writing_rules.md` §1 to §4. Keep the rules about the method and the keys. Leave out the rules that belong to the waiting-time study or to BMC. Terms use the area label of the spec (region EAR, country EAR). The allow-list takes 95, 1.96, 50 and 100, plus the design constants of the spec. List what was left out and why at the end.
   - `claude/HUB_changelog.md`: hub tag and commit, engine tag and commit, default settings, the test results in one line each, untested paths.
   - `claude/HUB_registry.md`: header row only (ID, date, source, extract date, licence, SHA-256 of data and spec, hub and engine tags, level, status).
   - `claude/HUB_request_template.md`: the request template.
3. Commit the build log to `docs/build_log.md`: every step, decision with its source (USER, VT, ESS, METHOD) and check with its result.
4. Remind Johan to remove the build inputs from the project files of the hub project, the VT package in particular, since it holds the locked results of an unpublished study. The ESS stratum table stays, since the golden ESS test needs it and it is never committed. From then on the repositories are the only source of code.

## Going public (later, by Johan's decision)
`smaihda` became public on 2026-11-20, with its two releases archived on Zenodo. A checklist in `docs/publication_checklist.md`, to be worked through before `smaihda-hub` becomes public:
- The waiting-time study, the first publication that mentions the repositories, is submitted or posted as a preprint. The S-MAIHDA and ESS preprints are already public (version 2 of each, CC BY 4.0).
- Juan Merlo and Raquel Perez Vicente agree to the publication. The licence files are final (2026-11-20).
- Every data file has its source, licence and attribution in `data/LICENSES.md`, no file holds personal data, and the ESS stratum table is in no commit of the history.
- README, CITATION.cff and `.zenodo.json` are complete, and the AI-use statement matches the build log.
- The Zenodo GitHub integration is switched on for `smaihda-hub` before its first public release, so that the release gets a DOI, as the releases of `smaihda` did.

## Rules for this chat
- Numbers in documents and reports come from a locked results file through keys. Documents of the project hold no results.
- No program computes a measure in a way that differs from the engine or SI-B. Where the VT or ESS program and the formula disagree, report it and stop.
- Commit at each STOP with a message that names the step, on `build/v1.0.0` only. Never commit analysis outputs, the ESS supplementary PDFs, the ESS stratum table, or data whose licence does not allow redistribution.
- Never change the visibility of a repository, create, delete or transfer a repository, merge into `main`, or create a tag or a release. Johan performs merges, tags and releases himself on GitHub; Claude prepares them (pull requests, the release checklist) and checks them afterwards.
- The build may run across several chats. At the end of each chat, commit and push the state on `build/v1.0.0` and write the next step in `docs/build_log.md`. The branch and the build log hold the state: a new chat reads the build log first and resumes at the next step written there.
- Unclear choices are asked, not assumed.
