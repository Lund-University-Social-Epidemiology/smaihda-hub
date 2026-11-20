# Build log

Every step of the build of smaihda-hub, the decision taken with its source, and each check with its result. Sources: USER (Johan Öberg), VT (the waiting-times analysis package), ESS (the ESS S-MAIHDA package), METHOD (the S-MAIHDA preprint and ESS SI-B).

Agent: Claude (Anthropic), model claude-opus-5-5.

## 2026-11-20. Design

| Step | Decision (source) | Check and result |
|---|---|---|
| Purpose | A hub that structures uploaded data, runs smaihda and delivers locked results, a full report and a report sheet. It does not write manuscripts (USER) | |
| Platform | The hub runs as a Claude project. The code lives in GitHub repositories, pinned by release tag and commit, and is never edited in an analysis chat (USER) | |
| Repositories | `smaihda` (engine) and `smaihda-hub` (pipeline) in the organisation of the Unit for Social Epidemiology, private until the preprints of the waiting-time and ESS studies are public and the co-authors agree (USER, with Juan Merlo) | Claude GitHub App installed on the organisation. Both repositories visible to Claude with push access |
| Licences | Hub code MIT, documentation CC BY 4.0, data per file. The engine's licence is chosen by its authors. Creative Commons advises against its licences for software (USER) | `LICENSE` (MIT) on `main`, `LICENSE-docs` added on `build/v1.0.0` |
| Data gate | Only published aggregated statistics and openly licensed anonymised survey microdata. The licence of each data file is recorded, and data that may not be redistributed are referenced, not copied (USER) | |
| Design documents | Project instructions, build prompt and request template committed to `docs/design/` | |
| Control of publication | Claude never changes visibility, creates, deletes or transfers a repository, merges into `main`, tags, releases, or pushes data or analysis outputs without an explicit request in the chat. Publication is Johan's manual step (USER) | Organisation settings changed at USER's request: members can no longer change repository visibility or delete or transfer repositories, only owners can. Checked after reload. The Claude GitHub App has read-only access to repository administration |
| Studies | One private repository per study in the organisation, created by Johan. Claude pushes an analysis package there only on request. At publication Johan makes it public and archives a release with a DOI (USER) | |
| Timing | The repositories become public when the waiting-time study, the first publication to mention them, is submitted or posted as a preprint. The S-MAIHDA and ESS preprints are already public under CC BY 4.0 (USER) | medRxiv pages of both preprints read: version 2 of each, CC BY 4.0 |
| Build inputs | The complete supplementary material of the S-MAIHDA and ESS preprints, the VT package v1.9.1 and the VT tools (USER) | |
| Reproduction without Claude | A study's results must be reproducible from its specification and data with the commands in the README alone, without Claude. Test 8 of the build prompt, run in GitHub Actions (USER) | |

## 2026-11-20. First build chat, stopped at step 1

| Step | Decision (source) | Check and result |
|---|---|---|
| Step 1, first attempt | Stopped because the VT package was missing. Nothing committed (build chat) | Inputs unpacked and hashed. The S-MAIHDA supplement ships engine v1.9.0 and the ESS supplement v1.10.0. The two Python engines gave identical output on the Malmö table, apart from the version line. R was not installed |
| ESS stratum table | Not in the ESS preprint: left out because ESS data are licensed CC BY-NC-SA 4.0. Never committed. The golden ESS test reads it from a path given at run time and is skipped in GitHub Actions with the reason stated (USER) | README of SI-7 in the ESS supplement |
| Engine licence | No licence file in `smaihda` until the authors decide. The deleted `LICENSE.md` was CC BY-NC 4.0. The published versions are available under CC BY 4.0 with the preprints (USER) | |
| Malmö table | Added as a public engine test that runs in GitHub Actions, CC BY 4.0 with attribution (USER) | |
| Engine layout and pin | `stata/`, `python/`, `r/`, one commit per published version mirroring its files. Pin v1.10.0 if the golden VT case is identical under v1.9.0 and v1.10.0 in Python and R (USER) | |
| Build prompt | Version 2 written with these decisions, push permission stated in the prompt, R installed in step 0 | `docs/design/build_prompt.md` |
| VT input | `VT_SMAIHDA_package_v1.9.1_for_hub.zip`: the VT package v1.9 full reduced to v1.9.1, with HUB_BUILD_NOTES.md, a manifest and the reconstructed Stata rebuild do-file. The ESS stratum table is not in it (USER) | Archive intact. The 8 SHA-256 recorded in the locked file match. The raw extract is identical to the project file of the waiting-time project. `SI-2c_ESS_validation.txt` compares with ESS v1.23 |
| Licences, final | `smaihda`: CC BY 4.0, the licence of its published versions, full legal code on `build/v1.0.0`. `smaihda-hub`: MIT for the code with the copyright line "The smaihda-hub authors (see CITATION.cff)", since the unit is not a legal person, and the full CC BY 4.0 legal code in `LICENSE-docs`. Settled once and for all (USER) | Licence texts taken unmodified from the SPDX licence list and compared with it |

## 2026-11-20. Second build chat: step 0 and step 1

Build prompt version 2. Details in `docs/design/step1_mapping.md` and `docs/design/step1_inventory.csv`.

| Step | Decision (source) | Check and result |
|---|---|---|
| 0.1 Environment | R and lme4 installed with apt (build prompt) | Python 3.13.18, numpy 2.5.3, scipy 1.18.1, pandas 3.0.5, matplotlib 3.11.2, openpyxl 3.1.5, PyYAML 6.0.3, R 4.3.3, lme4 1.1.35.1. Stata not available |
| 0.2 Repositories | Both attached with push access; work on `build/v1.0.0` only (USER, permission in the prompt) | Both private (GitHub API). `build/v1.0.0` checked out in both |
| 0.3 Licence files | Not changed (USER) | `LICENSE` of both repositories and `LICENSE-docs` present and unchanged |
| 1.1 Inputs | The VT package, the two supplements and the ESS stratum table from the project files; the prompt from the chat (USER) | SHA-256 of every input recorded. The VT tools zip and ESS v1.39 are missing |
| 1.2 VT manifest | | 156 of 156 files match `MANIFEST.sha256`; no file outside it. The 8 SHA-256 of `meta.sha256` match |
| 1.2 Inventory | Every file of the three packages given a proposal: copy, generalise, reference (test input) or leave out | 232 files, every one matched by exactly one rule |
| 1.3 Engine copies | | The four v1.9.0 engine files of the VT package are byte-identical to S1 to S3 File of the S-MAIHDA supplement and match `meta.sha256`. `SI-4b_compare_re_R.R` of VT is byte-identical to the ESS supplement's |
| 1.4 VT-specific logic | Listed with its place in the code and the proposal (build prompt) | Record-system changes and child and adolescent psychiatry are not in the v1.9.1 code |
| 1.5 Data files | Raw extract (CC0) and Malmö table (CC BY 4.0) committed; synthetic data MIT; ESS stratum table never committed (USER) | Proposed: third-party CC BY 4.0 material in `third_party/`, golden VT values in `data/golden_vt/` (for decision) |
| 1.6 Engine version, preliminary | Pin v1.10.0 if the golden VT case is identical under v1.9.0 and v1.10.0 in Python and R (USER) | VT main analysis: v1.9.0 reproduces the VT package exactly in Python (206 values, intervals included) and R (76 values); v1.10.0 is identical to v1.9.0 apart from the version lines. Malmö: R v1.9.0 reproduces the output of S6 Text exactly; v1.10.0 identical apart from the version line |
| 1.6 ESS table | | The ESS programs of the ESS supplement, run with v1.10.0 on the supplied table, reproduce the published SI-2, SI-3 (weighted), SI-4, SI-4b and SI-5 outputs, apart from line endings, a byte-order mark and the R and lme4 version line |
| 1.x Anomaly rule | | On the VT extract the rule as written flags 35 region-months, 25 of them Julys; relative to the national total of the period it flags 11, 4 in July. Both flag the confirmed record-system changes |
| STOP, step 1 | Mapping, engine tags and nine decisions put to Johan (`step1_mapping.md`, section 10) | |

## 2026-11-20. Step 1 STOP: decisions

Johan's answers to section 10 of `docs/design/step1_mapping.md`, recorded there in section 12.

| Step | Decision (source) | Check and result |
|---|---|---|
| Mapping | Approved, with `hub/tables.py`, `third_party/`, `data/golden_vt/` and `hub/r_twin/` as proposed. Terms of the ESS preprint; keys keep their names, labels and text follow the preprint (USER) | |
| Inputs | `VT_tools_for_hub_build_2026-11-20.zip` and `Article_ESS_S-MAIHDA_v1.39.pdf` added as project files (USER) | SHA-256 6f6286c6… and e9a72db6…. VT tools added to the inventory (237 files) |
| ESS v1.39 against the preprint | Checked as the build prompt asks (USER) | Word-by-word comparison: sections 2.3.1, 2.3.2, 2.4 and 3 differ only in the names of the supplements and in hyphenation. No difference in the measures, the six questions or any number. Other differences are editorial (abstract, ethics, data availability, Stata weighted check, AI statement) |
| Engine tags and pin | Go for `v1.9.0` and `v1.10.0`; pin v1.10.0; one commit per version with the published files plus `README.md` and `CITATION.cff` for that version (USER) | |
| `CITATION.cff`, `smaihda` | The six authors of the S-MAIHDA preprint in its order with ORCID iDs; preferred citation the S-MAIHDA preprint, version 2, doi:10.64898/2026.08.17.26360592 (USER) | |
| `CITATION.cff`, `smaihda-hub` | Author Johan Öberg, Unit for Social Epidemiology, Faculty of Medicine, Lund University, ORCID 0000-0002-0701-5155. The README thanks Juan Merlo and Raquel Perez-Vicente. Preferred citation added when the waiting-time study is published (USER) | |
| `third_party/` | Approved, with its own `LICENSES.md` and the README's licence statement extended to it. The ESS stratum table never goes there (USER) | |
| Golden VT values | `data/golden_vt/`, CC BY 4.0, attribution to the waiting-time study (Öberg, Perez Vicente, Midlöv, Merlo), noted as unpublished results until the study is submitted or posted (USER) | |
| Extra test references | The S8 toy spreadsheet as a hand-computed test; `text_numbers_decomposition.py` as a check of `hub/derived.py` on the Malmö table. Test references only, never sources of the hub's computations (USER) | |
| Weighting path | Tested by golden ESS test (a) where the ESS table is supplied, not in GitHub Actions. SI-3b out of v1.0.0, stated in the changelog (USER) | |
| Anomaly rule | Share of the national total of the same period against the area's median share, thresholds 50% and 200%, configurable; the data report also shows the national series by period (USER) | `build_prompt.md` updated (version 2.1) |
| Expected flags, golden VT | Södermanland September 2025 in both phases; Blekinge treatment February and March 2026 (USER, Socialstyrelsen) | `build_prompt.md` updated |
| Child and adolescent psychiatry | An error in the build prompt: a definition of the published statistics that concerns only the text of the waiting-time study. No logic to remove (USER) | Removed from step 1.4 of `build_prompt.md` |

## 2026-11-20. Step 2a: the engine repository `smaihda`

| Step | Decision (source) | Check and result |
|---|---|---|
| Layout | Folders `stata/`, `python/`, `r/`; one commit per published version with its files unchanged, plus `README.md` and `CITATION.cff` written for that version (USER) | |
| v1.9.0 | Commit `6daa02248cbda03a859d8b1ae622046296142b4c`: S1 File (`smaihda.ado`, `smaihda.sthlp`, `smaihda.pkg`, `smaihda_v1.9.0_test.do`), S2 File and S3 File of the S-MAIHDA preprint, version 2 (METHOD) | SHA-256 of each committed file equals the published file. Run from the commit on the Malmö table: R output identical to S6 Text, Python identical to the step 1 run |
| v1.10.0 | Commit `1ec2dc474f74bae9e6f8060f2b075ee85328a6a8`: `smaihda.ado`, `smaihda.sthlp` (SI-1), `S2_File_smaihda_python.py` (SI-2), `S3_File_smaihda_R.R` (SI-4) of the ESS preprint, version 2; `smaihda.pkg` and the test do-file removed, since v1.10.0 was published without them (ESS) | SHA-256 of each committed file equals the published file. Python and R output on the Malmö table identical to the step 1 run of v1.10.0 |
| `CITATION.cff` | Authors and preferred citation as given by Johan; v1.10.0 adds the ESS preprint under `references` as the publication of the weights option (USER) | Valid against schema 1.2.0 (cffconvert) for both versions |
| `README.md` | What smaihda is, versions, files and languages, installation per version, authors, how to cite, CC BY 4.0 with attribution to the authors and the two preprints (build prompt) | Written in the style of the akademisk-ton skill |
| Branch | `build/v1.0.0` pushed | Remote `build/v1.0.0` at `1ec2dc4`. Repository still private |
| Tags | Go for `v1.9.0` and `v1.10.0` (USER) | Annotated tags created locally on the two commits. The push of the tags was refused (HTTP 403 from the session's git proxy, which accepts branch pushes from this session). Not attempted by another route. The tags wait for Johan to push them |

## 2026-11-20. Merges, tags and releases: Johan performs, Claude prepares

| Step | Decision (source) | Check and result |
|---|---|---|
| Division of work | Johan performs every merge into `main` (through pull requests), every tag (through releases) and every release himself in the GitHub web interface; Claude prepares them. The engine tags wait until step 5; nothing depends on them, since the submodule pins commit `1ec2dc4` (USER) | Local tags of step 2a not pushed and not needed |
| Build prompt 2.2 | Step 5, the step 1 STOP, step 2a and the rules rewritten accordingly; each build chat ends by committing the state and writing the next step in the build log (USER) | `docs/design/build_prompt.md` |
| Release checklist | `docs/design/release_checklist.md`: order of the steps, merge with a merge commit (so that the tagged commits and the pinned engine commit stay in the history of `main`), and the exact commit, tag name, title and release notes of `smaihda` v1.9.0 (`6daa022`), v1.10.0 (`1ec2dc4`) and `smaihda-hub` v1.0.0 (commit and test lines filled in at step 5) (USER) | SHA-256 of the engine files in the notes taken from the commits |
| Pull requests | Created as drafts through the REST API: `smaihda` #1 and `smaihda-hub` #1, `build/v1.0.0` → `main`, each with the instruction to merge with a merge commit (USER) | Both open as drafts; `smaihda` #1 mergeable, 3 commits, head `1ec2dc4`. The hub pull request follows the branch until step 5 |

## 2026-11-20. Step 2b, part 1: skeleton, data, third-party material, engine submodule

| Step | Decision (source) | Check and result |
|---|---|---|
| Engine submodule | `engine/` = `smaihda` at commit `1ec2dc4` (v1.10.0), absolute HTTPS URL (USER, step 1.6) | `git -C engine rev-parse HEAD` = `1ec2dc474f74bae9e6f8060f2b075ee85328a6a8` |
| `data/` | Raw extract (CC0), Malmö table (CC BY 4.0), golden VT values in `data/golden_vt/` (CC BY 4.0, unpublished results), `synthetic/` (MIT), `LICENSES.md`, and `README.md` on how to rebuild the ESS table (USER, step 1 decisions 4 and 5) | Files byte-identical to the inputs (SHA-256 as in `step1_inventory.csv`) |
| `third_party/` | 25 files of the ESS S1 File (SI-1 to SI-7, without the engine files, `fig1_flow.py` and SI-3b), `text_numbers_decomposition.py` and its README (S6 File), the R output on the Malmö table copied from S6 Text, the S8 toy spreadsheet; `LICENSES.md` with source and attribution (USER, decisions 4 and 6) | Files byte-identical to the supplements, apart from the S6 Text output, which is the text of a document paragraph |
| README | Licence statement extended to `third_party/` and `engine/`; the ESS table is never part of the repository; author and acknowledgements as given by Johan (USER) | |
| `.gitignore`, `.gitattributes` | Analysis outputs, uploads, `analyses/` and any file named like the ESS stratum table excluded; `* -text` so that every file is stored and checked out byte for byte and `MANIFEST.sha256` holds on every platform (build prompt; METHOD) | The ESS table's name is ignored; the golden VT files are not |
| `CITATION.cff` | Johan Öberg, Unit for Social Epidemiology, Lund University, ORCID; smaihda v1.10.0 under `references`; preferred citation added when the waiting-time study is published (USER) | Valid against schema 1.2.0 |
| `setup.sh`, `requirements.txt`, `VERSION` | `setup.sh` checks the engine commit, installs R and lme4 with apt-get if absent and the Python packages if absent, and writes `environment_versions.txt` (build prompt) | Run in the build environment: engine at the pinned commit, versions recorded |

## 2026-11-20. Step 2b, part 2: ingest, stratum tables, specification

| Step | Decision (source) | Check and result |
|---|---|---|
| `profiles/socialstyrelsen_sdb.yaml` | Layout of the wide export (title, year and month rows, measure row, four index columns, footer), codes X (masked) and -- (unreported) with their meaning and source (Socialstyrelsen, 2026-11-06), label normalisation, CC0 (build prompt; PROFILE) | |
| `hub/ingest.py` | Copy of the reading part of `SI-7_build_stratum_tables_VT.py`, adaptations A1 to A7 in its header: layout from the profile, title and measures from the spec, codes from the profile, generic cells (VT) | |
| `hub/build_strata.py` | Copy of `main()` of the same program, adaptations B1 to B8 in its header: areas, dimensions, outcomes, periods and checksums from the spec; one stratum table per outcome in the ESS column schema; patient-chosen columns removed; added to the data report: additivity of the margins, strata below minn, smallest stratum, periods per area, national series by period, anomaly flags by the national-share rule (VT; USER, decision 8) | |
| `hub/spec.py` | Schema and validation of `<ID>_spec.yaml`, defaults of ESS v1.39 and VT (minn 10, B 2000, seed 2026, within-context bootstrap, recentred and truncated percentile intervals, threshold at the crude overall share, small stratum 30, anomaly rule), `strata_sociodem_id` from the order of dimensions and categories, locking with SHA-256 and the toolkit and engine commits (build prompt; ESS; VT) | |
| `tests/golden_vt/spec.yaml` | The VT case as a spec: outcomes `fv` and `tr` (the VT phase prefixes, so that keys keep their names), the 21 regions with county codes and letters, group flag `norra`, sex and age6, 13 months, checksums of the VT decision note, design constant 90, example regions AB, M, AC (VT) | Validates |
| Golden VT test, part 1 (`tests/golden_vt/test_build.py`) | Compares with `data/golden_vt/VT_results_locked_v1.9.1.json` | 47 of 47 checks pass: n and cases of all 252 + 250 locked cells; every in-scope build scalar (the patient-chosen ones out of scope); the four confirmed record-system changes are among the 11 anomaly flags. The hub's stratum tables also equal the VT tables column by column (13 columns, checked against the VT package in the build work area) |
| Unit test `tests/unit/test_spec.py` | | 6 of 6 pass, among them a spec changed after locking is caught |

## 2026-11-20. Third build chat: the engine releases, `smaihda` public

| Step | Decision (source) | Check and result |
|---|---|---|
| Merge, `smaihda` | Pull request #1 merged by Johan with a merge commit (USER) | `main` at `7f9f73a`, a merge commit with parents `2408ead` and `1ec2dc4`. `6daa022` and `1ec2dc4` are ancestors of `main`. The tree of `main` equals that of `1ec2dc4` |
| Releases, `smaihda` | `v1.9.0` and `v1.10.0` published by Johan. The first publication had the whole release checklist as notes; both releases were deleted and created again from the same tags with the notes of the checklist, before Zenodo archived them (USER) | Tag `v1.9.0` → `6daa02248cbda03a859d8b1ae622046296142b4c`, tag `v1.10.0` → `1ec2dc474f74bae9e6f8060f2b075ee85328a6a8`, as in `release_checklist.md`. Titles `smaihda v1.9.0` and `smaihda v1.10.0`. Neither draft nor pre-release, no attachments, `v1.10.0` is the latest release. Two releases listed. Notes (GitHub REST API) equal the code blocks of the checklist character for character after the line endings of the web form (CRLF) are read as LF: 1056 and 1420 characters, SHA-256 `c4400569…` and `ef9863e7…` on both sides. The SHA-256 of every file at each tag equals the value in the notes. `target_commitish` reads `main` for both, as for any release created from an existing tag. The tags decide the commit |
| Zenodo | Archived through the Zenodo GitHub integration. Concept DOI 10.5281/zenodo.24404837 (all versions), v1.9.0 10.5281/zenodo.24404838, v1.10.0 10.5281/zenodo.24404839 (USER) | Zenodo REST API: both records published, version `v1.9.0` and `v1.10.0`, software, CC BY 4.0, the six authors with ORCID in the order of `CITATION.cff`, related identifier `isSupplementTo` the tag on GitHub. The concept DOI has these two versions only and resolves to v1.10.0, so the releases with the wrong notes were not archived. The archive of each version holds exactly the files of its tag, SHA-256 equal file by file (9 files in v1.9.0, 7 in v1.10.0). The Zenodo description is the abstract of `CITATION.cff`, not the release notes |
| Visibility | `smaihda` made public by Johan, after the releases (USER) | GitHub REST API: `private: false`, licence CC-BY-4.0. Clone and fetch work without a credential: `git submodule update --init engine` checked out `1ec2dc4` in this chat. `smaihda-hub` remains private |
| Credential for the submodule | No token or repository secret: GitHub Actions and the analysis chats fetch `engine/` from the public `smaihda` without a credential. The open question of build chat 2 is closed (USER) | |
| Access in this chat | `smaihda-hub` attached with push access. `smaihda` read anonymously. Attaching it with push access was refused by the session's permission check and is not needed, since the engine work is done | |
| Build prompt 2.3 | `smaihda` public, fetched without a credential, cited with its DOIs; step 0.2 attaches `smaihda-hub` only; step 5 and the publication checklist adjusted (USER) | `docs/design/build_prompt.md` |
| README, `CITATION.cff` | The engine's repository, versions, commits and DOIs; cloning with `--recurse-submodules` without a credential for the engine; how to cite the engine (S-MAIHDA preprint and the version DOI); the references of the two preprints with their DOIs in "Method". `CITATION.cff` gives the v1.10.0 DOI in its reference to the engine (USER) | `CITATION.cff` valid against schema 1.2.0 (cffconvert) |
| Project instructions | `docs/design/project_instructions.md` changed in three places: cloning (`smaihda-hub` private until the waiting-time study is submitted or posted, `smaihda` public, the submodule fetched without a credential), publication (only the toolkit repository is still to become public), and the anomaly flags of the data report (the national-share rule of decision 8, with the national series by period). Johan pastes the file as the project instructions, so that the two are identical. `smaihda` is not attached again: nothing in it changes in this build, and a change to the engine is a new release, made only on Johan's request (USER) | |
| VT package | Added back as a project file by Johan, the same file as in step 1 (USER) | SHA-256 `30c3d9f5…` equals step 1.1. 156 of 156 files match `MANIFEST.sha256`; no file outside it |
| Hub release notes | In a file of their own, `docs/design/release_notes_v1.0.0.md`, which holds the notes and nothing else, so that its whole content is pasted. The checklist points to it, says never to paste the checklist, and records how a release with wrong notes is replaced. The target commit of the hub release is the commit that holds the filled notes and `TEST_REPORT.md` (USER) | `docs/design/release_checklist.md` |

## 2026-11-20. Step 2b, part 3: engine, R twin, derived quantities

| Step | Decision (source) | Check and result |
|---|---|---|
| `hub/run_engine.py` | Copy of `SI-2_smaihda_python_VT.py`, adaptations E1 to E6 in its header: the pinned submodule as engine, with a stop if its commit differs from the one recorded at locking; minn, B and seed of the locked spec set on the engine module; one stratum table per outcome with the alias; area label and plural of the spec, "individuals" for "contacts" (the word of ESS and the engine); output `<ID>_engine_output.txt` and `<ID>_engine_estimates.json` with provenance; a stop if the spec is not locked. `SI-2b_coAUC_EAR_VT.py` is taken in as the check of coAUC*EAR (adaptations C1 to C3), with a stop on a difference of 1e-12 or more, the assertion of `build_results_VT.py` (VT; step 1 mapping) | The 200 values of `SI-2_VT_estimates.json` reproduced exactly under v1.10.0, interval limits included; the printed lines equal `SI-2_VT_output.txt` after the normalisation stated in the test |
| `hub/r_twin/` | `run_r.R`, a copy of `SI-4_run_R_VT.R` with adaptations R1 to R4 (engine path, tables and aliases, minn, B and seed passed as the engine's own tokens, output files); `run.py`, new, calls it from Python and removes `SMAIHDA_B`, which the R engine would read in place of B; `compare.py`, a copy of `SI-4c_compare_python_R.py` with adaptations K1 to K3, which stops if a point estimate does not agree to 8 decimals (VT; project instructions, stage 2) | The R output equals `SI-4_VT_output.txt`, and the 76 R point estimates equal those of the VT package as text. The comparison output equals `SI-4c_compare_output.txt` after the names of the outcomes |
| `hub/derived.py` | Copy of `SI-2c_derived_measures_VT.py`: `derive()` and `reading()` unchanged apart from two lines, adaptations D1 to D8. Area names from the stratum table, labels of the sociodemographic strata from the display labels of the spec, the size threshold from `settings.small_stratum`. The validation against ESS v1.23 (`--ess`) moves to the golden ESS test (part 8), where it is checked against the preprint (VT; build prompt, test 2) | The 13,858 values of `SI-2c_derived_VT.json` reproduced exactly, the stratum labels and the readings of ESS Table 3 included |
| Most evident modifications (D5) | The rule of SI-2c pairs the stratum with the largest mean squared modification component with "the stratum of the same position in the other sex". Generalised as proposed by Claude: the pair is formed over a dimension with two categories, the second stratum having the other category of that dimension and the same categories of the others; otherwise only the four of the first stratum are selected and `gamma_msq_twin_sd` is empty. Unchanged for the ESS and VT designs | |
| D5, decision (closed) | Accepted, with one addition: the spec names the dimension in `twin_dimension`. Default: the first dimension when it has two categories (source DEFAULT, recorded in the analysis log). A named dimension that does not have two categories is refused when the spec is locked. When no pair is formed, the full report says so in the section on the most evident modifications. The build prompt is unchanged (USER) | `hub/spec.py`: `twin_dimension` validated, `twin_dimension()` gives the dimension and its source, `twin_map()` the pairs, `lock()` validates before it locks. `hub/derived.py` uses the map and writes the dimension, its source and whether a pair is formed. Unit test 14 of 14 (default, named, refused at validation and at locking, no default pair when the first dimension has more than two categories, pairs over a second dimension). Golden VT test part 2 unchanged in its results, 25 of 25 with the check that the pair is formed over sex by default |
| `hub/spec.py` | `lock()`, `lock_path()` and `check_lock()` take an optional folder for the lock file, so that the tests lock their spec in the output folder and do not write into `tests/` | Unit test 6 of 6 |
| `.gitignore` | The outputs of the new modules and lock files excluded | No tracked file is ignored |
| Golden VT test, part 2 (`tests/golden_vt/test_engine.py`) | The chain build, lock, Python engine, R twin, comparison, derived quantities, under the pinned engine v1.10.0, against the VT package v1.9.1 (engine v1.9.0). "Identical" means equal as floating-point numbers (build prompt, test 1) | 24 of 24 checks pass in 38 s: the SI-2 estimates file (2 × 100 values), the printed SI-2 lines (73) and SI-4 lines (83), Python and R to 8 decimals (2 × 38 point estimates, largest difference 6.0e-15), the 336 scalars of the locked file whose source is SI-2, SI-2b, SI-2c or SI-4c (167 per outcome, 21 with interval limits, and the two R flags), and the arrays regions, sd, cells and top_modifications (13,588 values). 14 scalars that `build_results_VT.py` computes from other scalars are left to part 5. Part 1 still 47 of 47 |

## Next step (written in build chat 2, updated in build chat 3, 2026-11-20)

State: steps 0, 1 and 2a done; step 2b parts 1 to 3 done. The `smaihda` releases are done and checked (section "Third build chat" above), and `smaihda` is public. The draft pull request `smaihda-hub` #1 is open. No question is open.

A new build chat reads this log, sets up the environment (`bash setup.sh` after cloning with `--recurse-submodules`; the engine needs no credential; the build inputs are project files of the hub project, `VT_SMAIHDA_package_v1.9.1_for_hub.zip` among them) and resumes at **step 2b, part 4**. The remaining parts of step 2b, in order, each ending with a commit and an entry in this log:

4. `hub/sensitivity.py` (from `SI-3a_masking_tables_VT.py` and `SI-3_sensitivity_VT.py`, and `SI-3_weighted_sensitivity.py` of ESS for weights). Golden VT test part 3: H2 to H6.
5. `hub/build_results.py` and `hub/keys.py` (from `build_results_VT.py`, `ms_keys.py`, `lib/vtfmt.py`), the key catalogue and `KEYS.md`, and the map of renamed VT keys (for example `over90` to `cases`, `region` to `area`). Golden VT test complete: every in-scope scalar of the locked file, the 14 scalars that `build_results_VT.py` computes from other scalars among them (bands, differences, `decomp_sum`, `VPC_ASD_share_region`, `d.crude_ratio`, `d.flag_share_cases`).
6. Level publication: `hub/bootstrap_compare.py`, `hub/re_compare.R` (calls `third_party/ess_si/SI-4_R/SI-4b_compare_re_R.R`), `hub/stata_kit.py`.
7. Reports: `hub/tables.py`, `hub/figures/`, `hub/report_full.py`, `hub/report_sheet.py`, `hub/check_numbers.py`, `hub/check_report.py`, `hub/write_with_keys.py`, `templates/`. The mapping of measures to the six questions is taken from Section 2.3.2 of the ESS preprint and the VT report sheet. The section on the most evident modifications says when no pair is formed (`twin_dimension` in `<ID>_derived.json`; D5).
8. Profiles `long_table` and `microdata_csv` (optional weights), synthetic data, `run_analysis.py` (`stage1`, `run`; the analysis log records the twin dimension of D5 with its source, USER or DEFAULT), `tests/run_tests.sh` and the remaining tests (golden ESS, with the validation of `hub/derived.py` moved there from SI-2c, golden Malmö, S8 toy, engine version, known and second structure, planted errors), `.github/workflows/tests.yml`, `docs/`.

Open question for Johan before GitHub Actions can run (step 3): `smaihda` is private, so the Actions run of `smaihda-hub` needs a credential to fetch the submodule, for example a fine-grained token with read access to `smaihda`, stored as a repository secret. Closed in build chat 3: `smaihda` is public, and no credential is needed.
