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

## 2026-11-20. Fourth build chat: step 2b, part 4, the sensitivity analyses

| Step | Decision (source) | Check and result |
|---|---|---|
| Environment | Clone with `--recurse-submodules`, `bash setup.sh` (build log) | Engine at `1ec2dc4` without a credential. Python 3.13.18, numpy 2.5.3, scipy 1.18.1, pandas 3.0.5, R 4.3.3, lme4 1.1.35.1. Inputs from the project files: SHA-256 of the VT package, both supplements, the VT tools and the ESS table equal step 1.1; 156 of 156 files of the VT package match its manifest |
| `hub/sensitivity.py` | Copy of `SI-3a_masking_tables_VT.py` and `SI-3_sensitivity_VT.py`, with `SI-3_weighted_sensitivity.py` of ESS for the weighted versions; adaptations M1 to M8, S1 to S5, W1 and W2 in its header. The margins of every dimension of the spec, in its order, in place of sex then age; an outcome without masked cells gets no handling; the measures of ESS SI-3 with the names of VT SI-3 and `AUC_area` for `AUC_region`; the main analysis checked against the engine estimates at full precision (VT; ESS) | |
| Engine input | The engine reads the versions as the rows of the written table, every value a string, as `run_engine.py` does. With integer area codes `np.unique()` orders the areas differently and coAUC*EAR differed in the last bits from the engine estimates (METHOD) | Main analysis equal to `<ID>_engine_estimates.json` at full precision in both outcomes |
| Spec | `masking.primary` (complete case only), `masking.sensitivity` (H2 to H6), `sensitivity_extra` (tag, label, outcomes, case and denominator as measures to add and subtract, optional floor), `weights` (engine prefix and label), `period.label` (the word for a period in labels; month in the VT spec) validated in `hub/spec.py` (build prompt; ESS) | Unit test 23 of 23 |
| `build_strata.load_and_build()` | The build in memory without writing, for `hub/sensitivity.py`; `run()` calls it | Golden VT part 1: 47 of 47; part 2: 25 of 25 |
| Golden VT test, part 3 (`tests/golden_vt/test_sensitivity.py`) | Against the locked file (build prompt, test 1) | 21 of 21 checks pass in 22 s. First visit: no masked cells, no handling (as in VT). Treatment: 49 region-months allocated, raking margin errors 1.4e-14 and 3.6e-15, H5 drops 51 region-months; the rows of `arrays.sensitivity` for the main analysis and H2 to H6 (label, N, K, 10 printed values each) and the 55 locked scalars of H2 to H6 identical |
| H2 to H6 against the VT package (build work area) | | The five tables of the handlings equal `SI-3_table_treatment_H2.csv` to `H6.csv` in every row (1,164 rows: area, stratum, n, cases and the coding columns). The allocation log equals `SI-3a_masking_tables_VT.json` (49 region-months, 4 cells capped, 51 region-months dropped by H5, the 8 regions dropped by H6). The 84 printed values of H1 to H6 equal `SI-3_sensitivity_VT.csv` |
| `sensitivity_extra`, mechanical check (part 3b of the test) | Checked against the arithmetic of VT SI-7 and SI-3 with three versions: an identity of the source (the main table byte for byte), the patient-chosen contacts removed from the numerator only (pooled cases and floor counts equal `fv.build.pc_cases`, `pc_floor_*` and `tr.*` of VT: 88 and 143 stratum-months floored), and the withdrawn patient-chosen version itself | The withdrawn version is refused: in one treatment stratum-month, Kronoberg, women 0-17, September 2025, the patient-chosen contacts exceed the published total (15 of 10), so the denominator is negative. VT summed it without a check; `tr.build.pc_N` includes the -5. For Johan: relevant to the pending rerun of that analysis in the waiting-time study |
| Weighting path (`tests/golden_ess/test_weighted.py`) | Run where the ESS table is supplied (`SMAIHDA_ESS_TABLE`), skipped with the reason stated otherwise; the table's SHA-256 checked first (USER, step 1 decision 7) | Run in this chat with the project file: the unweighted and the two weighted rows of the three outcomes, 9 rows of 46 values, identical to the published ESS SI-3 (`third_party/ess_si/SI-3_Weights/SI-3_weighted_sensitivity.csv`), interval limits included |
| `.gitignore` | The outputs of `hub/sensitivity.py` excluded | |

## 2026-11-20. Fourth build chat: step 2b, part 5, the locked results and the keys

| Step | Decision (source) | Check and result |
|---|---|---|
| `hub/keys.py` | Copy of `ms_keys.py` and `lib/vtfmt.py`, adaptations K1 to K5 in its header: the locked file given, not read at import; the specs `sd`, `sdlab`, `mlist` become `stratum`, `stratumlab`, `aplist`, and `month` becomes `period`; the words of a stratum from the spec (category field `text`, default the display label in lower case); `age` and the Swedish sort removed (VT; step 1 mapping) | Unit test `tests/unit/test_keys.py` 29 of 29: every spec, the refusal of an interval spec without an interval, of an unknown key, and the catalogue's matching |
| `hub/catalogue.py` | The key catalogue: pattern, unit, definition, reference (ESS section or table, SI-B section, engine label), program, and the formats of each unit. `hub/build_results.py` refuses a key outside it; `KEYS.md` is generated from it (build prompt, key catalogue) | 602 keys of the golden VT run, all in the catalogue |
| Key names | From the VT keys: the outcome alias for the phase prefix; region and country become area, month period, over90 cases, contacts n; in the derived quantities lt30 and ge30 become small and large, since they follow `settings.small_stratum`; Table 1 by dimension and category position (`t1.pct.<dim>.<k>`); the monthly series becomes `series.*`. The engine's `n_lt10` and `n_lt30` keep their fixed thresholds. Removed: the patient-chosen keys and the league table. Aliases `sd` and `re` reserved (build prompt; VT) | `docs/vt_key_map.md`, generated by `tests/golden_vt/key_map.py`: of the 692 VT keys, 385 same, 104 renamed, 55 removed, 148 of level publication (part 6) |
| `hub/build_results.py` | Copy of `build_results_VT.py`, adaptations R1 to R10 in its header: inputs from the output folder, keys of the catalogue, the build from the data report (with strata below minn, the smallest stratum, additivity and anomaly flags added), Table 1 by dimension, Table A and the series by period from the hub's files, the sensitivity versions with their full-precision estimates and the largest change over the measures of ESS Table 6, provenance with the toolkit and engine commits, and an Excel overview. SI-5 and SI-4b wait for part 6 (VT) | |
| Bands | The bands of ESS Table 5 equal those of Table 1 of the S-MAIHDA preprint (checked in both preprints), so the VT rule stands (build prompt) | |
| Golden VT test, part 4 (`tests/golden_vt/test_results.py`) | The whole chain from the raw extract to the locked file, against the VT locked file through the key map (build prompt, test 1) | 24 of 24 checks pass in 42 s: the 489 VT scalars kept or renamed identical, interval limits included (the 14 that `build_results_VT.py` computes from other scalars among them); the arrays areas, sd, cells, top_modifications, examples, table1, tableA, series and sensitivity identical value by value (15,000 values); `KEYS.md` and `docs/vt_key_map.md` equal to the output of the code |
| Spec | Categories may carry `text`, the words of the category in running text; the golden VT spec gives them (men, women, aged 0–17 to aged 80 and over) (VT) | |

## 2026-11-20. Fourth build chat: step 2b, part 6, level publication

| Step | Decision (source) | Check and result |
|---|---|---|
| `hub/bootstrap_compare.py` | Copy of `SI-5_bootstrap_comparison_VT.py`, adaptations I1 to I4 in its header: the pinned engine with the settings of the locked spec, one table per outcome, labels with the area of the spec, the engine key of each measure in the CSV (VT) | Against the VT package (build work area): the 22 rows of `SI-5_bootstrap_comparison_VT.csv` identical (220 values); the printed output identical apart from the engine version line and the file name |
| `hub/re_compare.R`, `hub/re_compare.py` | Copy of `SI-4b_run_RE_VT.R` (adaptations Q1 to Q3) with a Python runner, so that `run_analysis.py` can call it; `compare_re()` used unchanged from `third_party/ess_si/SI-4_R/`, its SHA-256 recorded with the outputs. A Python runner beside `re_compare.R` is added to the target structure for that reason (VT; step 1 mapping) | Against the VT package: `SI-4b_RE_VT_output.txt` identical apart from the outcome name in four lines; the summary and strata files identical as text (3,868 values). Same R 4.3.3 and lme4 1.1.35.1 as the VT run |
| `hub/stata_kit.py` | From `make_SI-1_do_VT.py`, `VALIDATION_GUIDE_Stata.md` and Raquel Perez Vicente's reconstructed rebuild do-file, adaptations T1 to T4: expected values from the locked file, `minn()`, `bootstrap()` and `seed()` of the spec in the call, a rebuild do-file generated from the profile and the spec (wide exports), a guide with the totals of the locked file; the Stata command copied from the pinned engine with its licence (VT) | The 18 expected-value lines equal those of `SI-1_VT_Stata_programs.do`; the only difference in the do-file is `minn(10)` written in the optional `compare` call. Not run in Stata: Stata is not available in the build environment |
| `hub/build_results.py`, `hub/catalogue.py` | SI-5 (`cluster.CCI`, `boot.shift_VPC_ASD_c`) and SI-4b (`re.<ctx>.*`, with the contexts strata and area, `re.VPC_re_minus_VPCstar`, `re.auc_diff_max`, `re.cls_diff_max`) at level publication, with the check of the printed false negatives of `compare_re()` (VT) | |
| Golden VT test, complete (`tests/golden_vt/test_results.py`) | The golden spec is of level publication, so the chain includes SI-5, SI-4b and the Stata kit (build prompt, test 1) | 31 of 31 checks pass in 70 s. Of the 692 scalars of the VT file, 637 identical in the hub (463 under the same name, 174 renamed) and 55 removed (patient-chosen, league table); every array identical, `bootstrap` and `re` included (about 18,000 values) |

## 2026-11-20. Fourth build chat: step 2b, part 7a, the checks of numbers and texts

| Step | Decision (source) | Check and result |
|---|---|---|
| `hub/check_report.py` | From `check_manuscript_doc_VT.py` of the VT tools, adaptations C1 to C6: the locked file, the spec and the text given; the allow-list of the build prompt plus the design constants of the spec; the superseded terms with the area label of the spec; the citation check only where a RIS file is given; the VT-only warnings removed; bold marks removed and a single asterisk kept (VT tools; build prompt) | Smoke test on the golden VT results: a passage of 6 keys passes; the same passage with a typed number fails with NUMBER WITHOUT KEY. The planted-error tests come with the full report (part 7c), whose output is their fixture |
| `hub/write_with_keys.py` | From `write_with_keys_VT.py`, adaptations W1 and W2 (VT tools) | Smoke test: 6 keys rendered, rows appended |
| `hub/check_numbers.py` | From `lib/check_numbers.py`, adaptations N1 to N4: the allow-list built from the spec and the method, each class stated (the four constants of the build prompt, the design constants, the settings, the band limits of ESS Table 5, numbers in the labels and periods of the spec, 0 to 9 as structure); version strings and commit hashes removed before the check; a check of the files given (VT; build prompt) | As in VT it is the second net: a typed number that equals some formatted stored value passes it, and `check_report.py` catches it |

## 2026-11-20. Fourth build chat: step 2b, part 7b, the report sheet

| Step | Decision (source) | Check and result |
|---|---|---|
| `hub/report_sheet.py` | Copy of `make_report_sheet_VT.py`, its layout kept, adaptations S1 to S7: one column per outcome (at most 3, else one sheet per group of 3); every word of the VT design from the spec; ESS terms where VT used superseded ones ("shared" for "common" in Q2, the measure of Q2 named as the stratum ARD modification components, "overall share" for "national share"); the Stockholm footnote, the prototype banner and the manuscript Figure 2 export removed, a provenance line added; text taken from the spec recorded as `spec.<path>` (VT; build prompt) | Golden VT sheet rendered (2 pages, Carlito embedded); page 1 matches the VT prototype in layout, scale and marks |
| Words of the reports in the spec | Optional fields: `units`, `outcomes[].case_words`, `sociodemographic[].label`, category `text`, `report.title`, `report.case_definition`, `report.data_note`, `figures.category_order`, validated in `hub/spec.py`; the golden VT spec gives the VT words (contacts, long waits, sex, age, women first) (build prompt: all text by rules in code) | Unit test 24 of 24 |
| Terms on the sheet | The sheet keeps the VT wording "contextual AUC*" and "contextual AUC", which Johan chose for the VT sheet on 2026-10-09; the full report uses the terms of the ESS preprint (coAUC*, coAUC, coAUC*EAR). For Johan at the step 4 STOP | |
| `hub/check_report.check_sheet()` | From `check_report_sheet.py`, adaptations P1 to P4: allow-list of the build prompt plus the design constants and `small_stratum`; text from the spec must equal the spec; the number check of `hub/check_numbers.py` as the second net (VT) | Golden sheet: 121 keys and 135 strings, 1,783 plotted values at their scale positions, 21 axis labels and band limits, 69 number tokens, 0 failures. Planted: a typed number (17.2) and a mark moved by 1.5 mm, each caught |

## 2026-11-20. Fifth build chat: decisions since build chat 4

| Step | Decision (source) | Check and result |
|---|---|---|
| Environment | Clone of `build/v1.0.0` with the submodule, `bash setup.sh` (build log) | Head `a921031`. `smaihda-hub` private (GitHub REST API). Engine at `1ec2dc4` without a credential. Python 3.13.18, numpy 2.5.3, scipy 1.18.1, pandas 3.0.5, matplotlib 3.11.2, openpyxl 3.1.5, PyYAML 6.0.3, python-docx 1.2.0, R 4.3.3, lme4 1.1.35.1. Inputs from the project files: SHA-256 of the VT package, both supplements, the VT tools and the ESS table equal step 1.1; 156 of 156 files of the VT package match its manifest |
| Access in this chat | The attach with push access, permitted in the build prompt, was refused by the session's permission check; attached read-only, then with push access after Johan wrote the permission in the chat (USER) | |
| Terms on the report sheet (closed) | The report sheet writes coAUC* and coAUC throughout, as the full report does, never "contextual AUC". Applied in part 7c and to the sheet of part 7b. Closes the first point left for the step 4 STOP by build chat 4 (USER) | |
| Stata kit (closed) | Not run before the release. The VT results it would check are identical to those validated in Stata on 2026-10-20. The release notes state that the kit was generated and its expected values checked against the VT do-file, but not run in Stata (USER) | `docs/design/release_notes_v1.0.0.md`: sentence added under "Untested or left out" |

## 2026-11-20. Fifth build chat: step 2b, part 7c, tables, figures and the full report

| Step | Decision (source) | Check and result |
|---|---|---|
| Report sheet, terms | coAUC* and coAUC throughout, as decided above: `hub/report_sheet.py` adaptation S4 extended; `check_sheet()` adaptation P5 accepts AUC only as coAUC, coAUC* or coAUC*EAR and refuses "contextual AUC" (USER) | Golden sheet: 121 keys, 1,783 plotted values, 0 failures. Planted "contextual AUC*" caught |
| `hub/keys.py` | K6: array paths into nested arrays (`arrays.examples.fv.table3.cells[...]`) and nested fields (`pct.sex.2`, `periods.2025-07.n`), an array name that holds a dot (`re.fv.strata`), the fraction fields of the hub's arrays. K7: `spec.<path>` reads a text of the spec, written with the spec t only, so that a label with digits (an age band) passes through a key (build prompt: every number through a key) | Unit test 38 of 38 |
| `hub/catalogue.py` | The arrays that the reports write through array paths are documented (`ARRAYS`), with a section of `KEYS.md`; keys `build.smallest_area` and `build.smallest_sd` (build prompt: the templates and the sheet use only catalogue keys) | `KEYS.md` equals the output of the code |
| `hub/build_results.py` | R11: the smallest stratum by area and stratum, and the anomaly flags of the data report as the array `flags.<o>`, so that the full report names them through keys | Golden VT results 31 of 31 |
| `hub/tables.py` | Copy of `tables/make_tables_VT.py`, adaptations T1 to T7: the layout of the ESS preprint, version 2 (VT followed ESS v1.23: its Table 2 gave the four levels, its Table 4 the components of variance, its Table 6 the measures by component), every number a key, formulas and the band limits of Table 5 as formula spans, the words of the spec, one panel or column per outcome, Table B (the national series by period, new), Tables SI-5 and S1 at level publication; the patient-chosen column, the league table and the open flags of VT removed (VT; ESS) | Against the VT tables: Table 1, 396 values of 44 rows identical; Table 3b identical; Table A, 616 cells identical with their masked counts; Table 6, every VT value present (the hub adds K to the Q2 row) |
| `hub/figures/` | Copies of the VT figure programs (`fig1_flow_VT.py`, `fig2_`, `fig3a_`, `fig3b_`, `fig3c_`, `figS1_`, `figS2_`, `fig4_shrinkage_`), adaptations in each header: the values from the arrays of the locked file (VT: recomputed from the stratum tables with the rules that `hub/derived.py` now applies), the grid of areas by strata from the spec, the colour group of the spec. Every value drawn and every number printed passes through `Fig.val()` or `Fig.lab()` and is recorded in `<ID>_figures_keys.csv`. Level standard: Figures 1, 2, 3a; level publication adds 3b, 3c, S1, S2, S9 (project instructions) (VT) | `check_report.py --figures`: 14 figures, 9,803 values drawn and 1,970 labels printed, 0 failures. Figure 3b of treatment equal to the VT figure cell by cell (values, bold cells, outlines, empty cells), compared by eye |
| Check of the figures | By value and printed label, not by position: the figures are drawn with matplotlib, whose marks carry no keys (the sheet's SVG marks do). For Johan at the step 4 STOP | Planted: a value drawn and a label printed that differ from the locked file, each caught |
| `hub/report_full.py` | From `review/make_review_VT.py`, adaptations F1 to F4: the sections of the build prompt; text and tables through keys, recorded in `<ID>_keys.csv`; the answers to Questions 1 to 6 by rules in code after Section 3 of the ESS preprint (bands, raised or lowered, above or at chance, the largest of CCI, G and CMI, the pair of rule D5 or the statement that none is formed, singular or plural by the stored count); captions of VT generalised; Markdown and Word; `--notes` renders the analyst notes, a passage written with keys (build prompt; ESS; VT) | Golden VT full report: 2,222 key rows, 1,854 numbers in the text, all from keys, 52 formula spans, 0 failures of `check_report.py`. The Word file opened in LibreOffice: tables, figures and captions in place |
| `hub/check_report.py` | C7: the phrase "fewer than / at least <small_stratum> <unit>" with the unit of the spec, "version <n>" of a cited document set aside. C8: the references not checked. C9: formula spans checked against the formulas of the toolkit; spec keys; text written through keys set aside as whole words only (a one-letter area code cut "SI-5" before). C10: the context warning cleans the context as it cleans the text. `check_figures()` and `--figures`, new (VT tools; build prompt) | |
| Templates | `templates/`: `spec_template.yaml`, `request_template.md` (from `docs/design/request_template.md`, with the words of the reports and the twin dimension), `analysis_log.md`, `HANDOFF.md`, `full_report.md` (the sections and the analyst notes), `report_sheet.md` (build prompt) | The spec template parses as YAML |
| Planted errors | `tests/planted_errors/test_planted_errors.py`: the 13 tests of `test_check_manuscript_doc_VT.py`, adapted, on the full report of the golden VT case, built in the test and never committed; new: a formula span not generated by the toolkit, a typed number in a table cell, the references not checked, a typed number and "contextual AUC" on the sheet, a figure value and a figure label changed, a key outside the catalogue (VT tools; build prompt) | 23 of 23 |
| All tests | | Unit 38 of 38 and 24 of 24; golden VT 47 of 47, 25 of 25, 21 of 21, 31 of 31; golden ESS weighted 9 of 9 (ESS table from the project file); planted errors 23 of 23 |

For Johan at the step 4 STOP (layout and wording rules):
- The full report and the sheet write "share" (the crude share, the overall share), the ESS preprint "prevalence". Keep "share", or write "prevalence" in the full report?
- The check of `hub/check_report.py` is stricter than the ESS preprint in a few places, and the full report follows the check: "modification" only as "modification component" ("the most evident modification components", the reading "Almost no modification component"), no number without a key ("Second example" for "Example 2"), no AUC other than coAUC (Table 5 is titled "categorisation of the VPC and of the area under the ROC curve"), no semicolons (the abbreviations under Table 6 as sentences).
- `check()` still accepts "contextual AUC" in a text of a writing project (the VT rule); the sheet refuses it, and the full report does not use it. Refuse it in every text as well?
- Figure S2 has its panels row by row in the order of the figures, four per row (VT: men in columns 1 and 2, women in 3 and 4, by pairs of age groups).
- `templates/` falls under the MIT licence of the code, as the README states it. Or under CC BY 4.0 with `docs/`?
- For information, from part 4 (unchanged): the withdrawn patient-chosen version of VT has a negative denominator in one treatment stratum-month (Kronoberg, women 0-17, September 2025: 15 patient-chosen of 10 contacts), which VT summed without a check (`tr.build.pc_N` includes -5). Relevant to the pending rerun in the waiting-time study, not to the hub.

## 2026-11-21. Review of part 7c by Johan, decisions a to e

Johan reviewed head `83e3b29` from `a921031`, rebuilt the golden VT case and ran the three checks with the counts of
build chat 5 (USER, 2026-11-21). To fix in part 8, before step 3 (USER):

| Item | What | Status |
|---|---|---|
| 1 | Small strata: the Methods sentence said that strata below `settings.small_stratum` are left out of the figures, which only Figure 3a does. Follow `figS2_radar_VT.py` for Figure S2, make the sentence true for each figure produced at the level of the spec by a rule in code, and test a disagreement between the sentence and the figures | Part 8, below |
| 2 | The Tjur reading of Question 3 gave a second number (`d.tjur_std_diff`, the VPC* before the correction for binomial noise) beside the VPC*. Say what the number is, or read the corrected VPC* as the ESS preprint does | Part 8, below |
| 3 | "prevalence" in the note under Table 5 becomes "share" (decision a) | Part 8, below |
| 4 | Precision of the claims of `TEST_REPORT.md` and the release notes: the planted-error suite holds 23 checks, 17 planted errors that must fail, the swapped numbers that must give the CONTEXT warning, and 5 clean controls that must pass; the comparisons with the VT tables and figure are one-off comparisons of build chat 5 that the repository cannot repeat | Part 8, below |

The one-off comparisons of build chat 5, made in the build work area with the VT package v1.9.1 (not repeatable from the
repository, no fixture added): hub Table 1 against `tables/Table1.md`, 396 values of 44 rows, exact equality (the VT
column of patient-chosen waiting left out); hub Table 3b (treatment) against `tables/Table3_tr.md`, exact equality of
every value; hub Tables A1 and A2 against `tables/TableA_fv.md` and `tables/TableA_tr.md`, 308 cells each, exact
equality with the masked counts; hub Table 6 against `tables/Table6.md`, every value of VT present, the hub adds K to
the row of Question 2; hub Figure 3b of treatment against `SI-6_Figures/fig3b_deviations_heatmap_treatment.png`,
visual comparison (values, bold cells, dotted outlines, empty cells). The report of build chat 5 wrote "Table 3" for
Table 3b.

Decisions on the questions for the step 4 STOP (USER, Johan, 2026-11-21), closed:

| | Decision |
|---|---|
| a | Share. Both reports keep "share". Prevalence is the proportion of persons with a condition, and the units of the hub are often not persons (VT: care contacts). A word of the spec for this term can come after the release |
| b | The stricter check is accepted as written: "modification" only as "modification component", "First example" and "Second example", Table 5 titled without "AUC", the abbreviations under Table 6 as sentences |
| c | "contextual AUC" is refused in every text. The VT manuscript also writes coAUC* and coAUC (VT roadmap R1, revised 2026-11-20), so the exception no longer has a use. The full term at its definition ("contextual area under the ROC curve") still passes. A planted error: "contextual AUC*" in a text of a writing project fails |
| d | Figure S2. When rule D5 forms a pair, the two categories of the twin dimension stand side by side, as in VT: the first category in columns 1 and 2, the second in columns 3 and 4, a row per pair of the other strata in the order of the figures, with a half row at the end when their count is odd. When no pair is formed, the figure order stays, four per row. The figure is read for Question 2, where the pair is compared |
| e | `templates/` is under MIT with the code. The section on licences in the README says so explicitly |

Added to the list for the step 4 STOP (wording, no change now) (USER):
- "rule D5" appears in the text of Question 2. A reader of the report does not know the rule.
- The note under Table 3a writes "This happens in 0 of the 252 strata, which carry 0.0% ...". A rule for the case of zero is needed.
- Checks: "by at most 0.00 points" (`re.cls_diff_max`, written with spec 2, stored value 0.0043).
- Sensitivity analyses: the changes are written with spec 2 (16.10, 3.90, 7.90, 1.30, 3.60). The stored values are differences of values rounded to one decimal, and the text elsewhere uses one decimal.
- The caption of Figure 2 writes "First example, First visit.": the outcome label keeps its capital after a comma.

The `.gitignore` patterns for `third_party/ess_si/` stay as planned for part 8 (USER).

## Next step as of 2026-11-20 (build chat 5), superseded

State: steps 0, 1 and 2a done; step 2b parts 1 to 7c done and pushed (last commit of build chat 5: part 7c, tables, figures,
the full report, templates and planted errors). Every test passes (above). The draft pull request `smaihda-hub` #1 is open.
No question is open; the points above wait for the step 4 STOP.

A new build chat reads this log, sets up the environment (clone with `--recurse-submodules`, `bash setup.sh`; the build
inputs are project files of the hub project; Playwright with Chromium and the Carlito font for the report sheet, and
LibreOffice to look at the Word file, were present in build chat 5) and resumes at **step 2b, part 8**:

8. Profiles `long_table` and `microdata_csv` (optional weights; the weighted versions of `hub/sensitivity.py` need the
   four weight sums per stratum), synthetic data, `run_analysis.py` (`stage1`: data report and draft spec; `run`: lock
   check, engine, R twin, derived, sensitivity, level publication, results, figures, full report, report sheet, the
   three checks of `hub/check_report.py` (text, sheet, figures), package with `MANIFEST.sha256`; the analysis log
   records the twin dimension of D5 with its source), `tests/run_tests.sh` writing `TEST_REPORT.md`, and the remaining
   tests: golden ESS (the ESS programs of `third_party/` with the pinned engine; the derived measures against the
   numbers of the ESS preprint, from SI-2c's validation; `tests/golden_ess/test_weighted.py` is written), golden Malmö
   (R output of S6 Text; `text_numbers_decomposition.py`), the S8 toy spreadsheet, the engine version test (golden VT
   and Malmö under both engine tags, in Python and R, in the manner of `diff_versions_VT.py`), known structure, second
   structure (a long table with another number of areas and three dimensions, synthetic microdata; the full report
   and the sheet must pass their checks on them too), the remaining planted errors (a spec changed after locking, a
   file that fails the manifest, an engine commit that differs from the pinned one; `tests/planted_errors/` holds the
   others), `.github/workflows/tests.yml`, `MANIFEST.sha256`, `CHANGELOG.md`, `.zenodo.json`, `docs/` (how the hub
   works), and the README (how to run without Claude, the format of the specification, `templates/`). Also: six tracked
   files of `third_party/ess_si/` (SI-3, SI-4b and SI-5 outputs and `SI-5_bootstrap_comparison.py`) match output
   patterns of `.gitignore` (`*_sensitivity.csv`, `*_bootstrap_comparison.*`, `*_RE_output.txt`); they stay tracked, but
   the patterns should name only the outputs of the hub (`<ID>_...`) before `MANIFEST.sha256` is written. Then step 3
   (STOP).

## 2026-11-21. Build chat 5, part 8: the review of part 7c closed, the remaining tests, the files of the release

Commits on `build/v1.0.0`: `3e1e129` (readers, profiles, `run_analysis.py`, manifest, golden Malmö), `6eb0985` (synthetic
tests), `de3008e` (golden ESS, engine version, planted toolkit errors), `88c59b5` (S8 toy test, test runner, workflow,
documentation, `MANIFEST.sha256`). `TEST_REPORT.md` was produced from `88c59b5` with a clean working tree.

### Items 1 to 4 of Johan's review of part 7c

| Item | Done |
|---|---|
| 1 | Small strata (commit `478b284`): each figure module states how it treats a stratum below `settings.small_stratum` (`hub/figures/common.SMALL_RULE`: Figure 2 drawn, Figure 3a left out, Figures 3b, 3c and S1 outlined, Figure S2 drawn, Figure S9 hollow), records each small stratum in the figures keys file with spec `small`, and the Methods sentence is written from these rules for the figures produced at the level of the spec (`small_sentence()`). `check_figures()` (C12) compares the treatment recorded with the rule and the sentence of the full report with the one the rules give. Three planted errors fail: `small_stratum_against_rule` (a figure that treats a small stratum against its rule), `small_stratum_unrecorded` (a small stratum drawn without its record) and `small_sentence_untrue` (a sentence that the rules do not give) |
| 2 | Tjur reading of Question 3: the full report reads the corrected VPC\* as the ESS preprint does, and gives no second number: "Read as proposed by Tjur, the {U} with {cases} lived in strata whose share was on average {VPC_ASD_c\|1} points higher than that of the strata of the {U} without, the reading of the corrected VPC\* where all strata have the same size and there is no binomial noise." The ESS preprint (Section 3, Question 3) reads 10.4 points, the corrected VPC\* of the C-SD strata, in the same way (golden ESS, test b). The sentence passes the check of the full report in every test case |
| 3 | The note under Table 5 says "share of the outcome" (commit `478b284`) |
| 4 | `TEST_REPORT.md` is written by `tests/run_tests.py` from the run itself: one row per test with what it checks and its summary line, and the planted errors by kind, with their names. The suite now holds 33 checks: 24 planted errors that must fail, the swapped numbers that must give the CONTEXT warning, and 8 clean controls that must pass (part 7c: 27 checks, 21, 1 and 5; the review counted 23, 17, 1 and 5 before the planted errors of items 1 and c were added). The comparisons with the VT tables and Figure 3b are listed in the report under "One-off comparisons of build chat 5 (not repeated by these tests)", each with what was compared. The release notes take their test lines from the report |

Decisions a to e of the review are in force as recorded above: a, "share" in both reports; b, the stricter check as
written; c, "contextual AUC" refused in every text, "contextual area under the ROC curve" accepted, with the planted
errors `contextual_AUC_in_text` ("contextual AUC\*" in the full report) and `sheet_contextual_AUC`; d, the pair layout of Figure S2 (`hub/figures/figS2_radar.layout()`);
e, `templates/` under MIT, stated in the README. One interpretation of d for the step 4 STOP: the first category of
the twin dimension is the first category of that dimension in the spec (VT: men in columns 1 and 2, as `figS2_radar_VT.py`).

### New tests and their counts

| Test | Checks | Result at `88c59b5` |
|---|---|---|
| `tests/synthetic/test_synthetic.py` | 21: known structure (a) to (c) with the tolerances of the build prompt, set before the run; second structure, long table (level publication: masked cells, an area-quarter not reported, H2 to H6, bootstrap and random-effects comparisons, Stata kit) and microdata (stratum table equal to the table the records were drawn to, records left out counted, weighted version); both pass every check of the full report and the sheet | 21 of 21 |
| `tests/golden_ess/test_programs.py` | The ESS programs SI-2, SI-4, SI-4b and SI-5 with the pinned engine against the published outputs, line by line (5 outputs, 408 lines) | 5 of 5 reproduced; SI-4b differs only in the line naming R and lme4 (R 4.3.3, lme4 1.1.35.1 here; R 4.6.1, lme4 2.0.6 in the preprint) |
| `tests/golden_ess/test_derived.py` | 115 numbers of the ESS preprint text (main text, Tables 3 and 6, Figures 2 and 3a, S2 Text) against `hub/derived.py`, starting from the 78 of `SI-2c_ESS_validation.txt` | 115 of 115 |
| `tests/engine_version/diff_results.py` | Golden VT and Malmö under v1.9.0 and v1.10.0, Python and R: 226 estimates and 87 printed lines (Python), 228 point estimates and 83 printed lines (R), per case | No value or line changed; the pin of v1.10.0 stands (decision 6) |
| `tests/planted_errors/test_planted_errors.py` | P6, the planted errors of the toolkit with a control each: a spec changed after locking (`run_analysis.run` stops), a file that differs from `MANIFEST.sha256` and an engine commit that differs from the pinned one (`check_toolkit` stops) | 33 of 33 |
| `tests/s8_toy/test_toy.py` | 47: the toy example of S8 File, run end to end, against every measure, variance and cell value of the spreadsheet and its check cells | 47 of 47 |
| `tests/readme_run/test_readme.py` | 4: the README command on the golden VT spec passes every check, the package holds the full report, the sheet, the keys, the log and the manifest, and the locked results equal those of `golden_vt/test_results` | 4 of 4 |
| `tests/golden_malmo/test_malmo.py` (part 8, `3e1e129`) | 15 | 15 of 15 |

Numbers that differ between ESS v1.23 and the preprint (`test_derived.py` prints them): no derived number changed its
value. The floor share is "about 6%" and "6%" where v1.23 had "at most 6"; 40.9% is the observed prevalence of Croatia
in Figure 2, no longer the largest C-SD prevalence; +7.3 and -3.4 points are the composition gaps of Denmark and
Bulgaria in S2 Text, no longer the largest rise and fall; the uncorrected VPC\* (11.1%) and crude VPC (9.8%) of the
C-SD strata moved from the note of Table 4 to S2 Text B.3; the two country VPC values of that note (1.0% and 1.0%) left
the text. The places in v1.23 are those of the labels of SI-2c, since the text of v1.23 is not among the build inputs.
Engine numbers changed with the correction of engine v1.8.1: the upper limit of the VPC\* of the C-SD strata for poor
health (11.19 to 11.20), the CCI for poor health (8.97, 7.75 to 10.45, to 8.99, 7.77 to 10.47; Table 6 9.0, 7.8 to
10.5), and the lower limit of the VPC\* for fair or worse health (21.89 to 21.90).

### Step 3: the run of all tests

`bash tests/run_tests.sh all` with the ESS stratum table supplied, on `88c59b5`, clean tree: 14 of 14 tests passed, none skipped (13 minutes; `TEST_REPORT.md`). GitHub Actions on `88c59b5`: the fast job passed on the push (run 44885470659) and on pull request #1 (run 44885471498), 5 of 5 tests, with R 4.3.3 and lme4 1.1.35.1 installed by `setup.sh` and the engine submodule fetched without a credential. The golden job runs on tags and by hand (workflow_dispatch); it has not run yet, so the standing proof of test 9 in Actions is still to come. In Actions the three golden ESS tests are skipped and the report says why. The release notes take their test lines from `TEST_REPORT.md`.

### Changes to the toolkit in part 8 (adaptations)

| Module | Change |
|---|---|
| `hub/check_report.py` C14 | The words of the spec for the period, the unit and the area are not number words (a period called "quarter"); on the report sheet the key spans are removed before the patterns of the questions and tables |
| `hub/check_numbers.py` N5 | Numbers inside the texts of the spec written through text keys (dataset, licence, title, data note, case definition) are allowed ("CC BY 4.0") |
| `hub/build_results.py` R13 | A derived quantity that does not exist for the data (the largest rise by standardisation where no area is raised, as with equal cell sizes) is stored as null |
| `hub/report_sheet.py` S8 | With one period the subtitle names it once and the data line leaves out the number of periods pooled (the Malmö sheet wrote "cross-section to cross-section" and "1 tables pooled") |
| `hub/report_full.py`, `hub/tables.py` | "was" and the singular "area-period" when one area-period is not reported |
| `hub/manifest.py` | The records of the build and the tests (`TEST_REPORT.md`, `docs/build_log.md`, the release notes and checklist) are not listed, so that the target commit of the release differs from the tested commit only in them, as the release checklist requires |
| `run_analysis.py` | `check_toolkit()` takes another engine checkout or manifest (for the planted errors); MIT data count as redistributable |
| `hub/spec.git_commit()` | git's message on a folder without git is not printed |
| `setup.sh`, `requirements.txt` | Playwright with Chromium and the Carlito font, for the report sheet PDF |

Also written: `tests/run_tests.sh` and `tests/run_tests.py`, `.github/workflows/tests.yml` (fast tests on every push;
all tests on tags and by hand; the engine submodule fetched with plain git over HTTPS after a checkout that keeps no
credential), `MANIFEST.sha256` (140 files), `CHANGELOG.md`, `.zenodo.json`, `docs/how_the_hub_works.md`, and the
README sections on running an analysis, the specification, reproducing a published study and the tests. The
`.gitignore` keeps the files of `third_party/ess_si/` (`!third_party/ess_si/SI-*/*`) before the rules on the ESS stratum
table, which stays ignored everywhere, `third_party/` included.

## Next step as of 2026-11-21, after part 8 (build chat 5), superseded

State: steps 0, 1, 2a and 2b done and pushed; step 3 run. **Step 3 STOP**: Johan reads `TEST_REPORT.md` and the GitHub
Actions run of the fast tests on `build/v1.0.0` (the golden job runs on tags or by hand with "Run workflow"). After his
approval, step 4 (STOP): the points listed above for the step 4 STOP, then the release (step 5) from
`docs/design/release_checklist.md`. A new build chat reads this log, sets up the environment as described under
"Next step (written in build chat 5, 2026-11-20)" and runs `bash setup.sh` and `bash tests/run_tests.sh` with
`SMAIHDA_ESS_TABLE` pointing to the ESS stratum table of the project files.

## 2026-11-21. Johan's review of part 8 and step 3; the golden run; step 4 prepared

Johan reviewed head `5686e84` from `83e3b29` and reran the tests on `5686e84` (11 passed, 0 failed, 3 skipped without
the ESS table; manifest 140 files, 0 problems) (USER, 2026-11-21). Step 3 is approved on one condition: the golden job
passes in GitHub Actions on `build/v1.0.0`. The exclusion of the build and test records from `MANIFEST.sha256` is
accepted. Decision d is revised: the categories of the twin dimension follow `figures.category_order` where the spec
gives one, otherwise the order of the spec (VT: women in columns 1 and 2, as in Figures 3b and 3c). Added to the step 4
list: state the tolerance of the engine version test (1e-9, not "full precision"); move the actions to versions that
run on Node 24, provided no test changes. After step 4: all tests again with the ESS table on the final commit,
`TEST_REPORT.md` and the test lines of the release notes regenerated, the fast and golden jobs passed on that commit.

**The golden run.** Dispatched through the API with Johan's permission (`gh workflow run tests.yml --ref
build/v1.0.0`): run 44905918253, event workflow_dispatch, on `5686e84`. The fast job passed. The golden job failed:
9 passed, 2 failed, 3 skipped (golden ESS, no table, with the reason). Failed: `golden_vt/test_results` (26 of 31
checks) and `readme_run/test_readme` (0 of 2: the README command did not end with every check passed). Both pass
here and on Johan's machine. The failing lines are in the artifact TEST_REPORT-golden, whose download host this session
cannot reach; the job log holds only the summary lines. Ruled out here, by rerunning `test_results` on `5686e84` with
the versions the golden job installed: numpy 2.5.5, pandas 3.1.1 and PyYAML 6.0.4 (31 of 31). The R stack of the
runner equals the one here (R 4.3.3, lme4 1.1.35.1, Matrix 1.6.5, the same reference BLAS 3.12.0). Not reproduced
here: Playwright 1.65.2 with its Chromium (download host blocked); it cannot explain `test_results`, which renders no
report sheet. The step 3 condition is not met. `tests/run_tests.py` now prints the failing lines of a failed test
into the log as well.

**Step 4, prepared (not yet at the STOP):**

| Module | Change |
|---|---|
| `hub/figures/figS2_radar.py` S2b | The twin categories in the order of `figures.category_order`, else of the spec (decision d revised) |
| `hub/report_full.py` F5 | Question 2 names the stratum that differs from the top stratum only in the twin dimension, not "rule D5"; the changes of the sensitivity analyses with one decimal; the largest differences of the checks with the fewest decimals, 2 to 4, that show a digit other than zero (`dmax()`: "0.004" for `re.cls_diff_max`); the caption "Figure 2, <outcome>. First example." as those of Figures 3a to S2 |
| `hub/tables.py` T8 | The note of Table 3a when no expected share is negative: "No expected share is negative in the 252 strata, so the floor of the scale does not enter the modification components" |
| `.github/workflows/tests.yml` | `actions/checkout@v7`, `actions/setup-python@v7`, `actions/upload-artifact@v7` (Node 24); the inputs used are unchanged in v7 |
| `tests/engine_version/diff_results.py`, `tests/run_tests.py`, release notes | The tolerance of 1e-9 stated |

Golden VT rendered with these changes: full report 2,220 key rows, 1,854 numbers in the text, all from keys, 52 formula
spans, 0 failures; figures 14, 9,803 values drawn, 1,970 labels, 18 small strata, 0 failures; report sheet 121 keys,
1,783 marks, 0 failures. Fast tests on the changes: 5 of 5.

## Next step as of 2026-11-21, after the golden run (build chat 5), superseded

Find why `golden_vt/test_results` and `readme_run/test_readme` fail in the golden job: from the "Failing lines" of the
artifact TEST_REPORT-golden of run 44905918253, or from a new golden run (Johan's permission), whose log now carries
the failing lines. Fix, then the golden job must pass (step 3 condition), then the step 4 STOP with the rendered golden
VT files, then all tests on the final commit as listed above.

## 2026-11-21. The failing lines of golden run 44905918253; decisions a to d

Johan downloaded the artifact TEST_REPORT-golden of run 44905918253 (USER). Its failing lines:
`golden_vt/test_results`: 54 of the 637 scalars compared differ, those shown re.* model estimates (for example
`fv.re.strata.tau2` 0.389466500200534 against 0.389466438717478, `fv.re.strata.icc_latent` 10.5852426852523 against
10.5852411910983, relative differences about 2e-7; `fv.re.strata.mor` and `fv.re.strata.VPC_re` also differ), and the
four re arrays, where `p_re` differs from about the tenth decimal. `readme_run/test_readme`: `FileNotFoundError: [Errno 2]
No such file or directory: 'pdftoppm'`, so no package.

Diagnosis (Johan and his review agree): (1) only values of the random-effects comparison differ; every simple-means
value, interval limit and other array is identical on the runner, and the runner's package versions give 31 of 31
here. The cause is the processor: glmer (bobyqa, nAGQ 7, `hub/re_compare.R` with SI-4b of ESS) stops at a convergence
tolerance, and another floating-point path stops a little elsewhere; digits beyond the optimiser's tolerance carry no
information, so exact equality is the wrong comparison for these values. (2) `pdftoppm` (poppler-utils) is an
undeclared system dependency of `hub/report_sheet.py` (PNG previews of the sheet PDF), present in the build and review
sessions and absent on the runner; the README test exists to catch this.

Decisions (USER, Johan, 2026-11-21):

| | Decision | Done |
|---|---|---|
| a | The golden comparison of the random effects. Every simple-means value stays compared with ==, the re.* keys that are simple means included. The values from the glmer fits (model estimates, values derived from them such as the differences from the simple means, and the arrays re) pass when (1) they are identical when rounded to the precision at which the full report, the tables and the report sheet print them, and (2) \|hub - VT\| <= 1e-5 x max(\|hub\|, \|VT\|), with an absolute floor of 1e-12. Set before the remaining differences are inspected; it rests on the convergence of the optimiser. The keys under rule (2) fixed by pattern. Stop and report if a simple-means key differs, a glmer value exceeds the tolerance, or a value changes at the printed precision. The README test keeps comparing its results with those of `test_results` with ==. `TEST_REPORT.md`, the description of the test and the release notes state the rule | `tests/golden_vt/re_tolerance.py`: `SIMPLE_MEANS` (`<o>.re.<level>.AUC_sm`, `K`, `sm.*`), `GLMER` (`<o>.re.<level>.tau2`, `icc_latent`, `icc_band`, `mor`, `VPC_re`, `AUC_re`, `auc_diff`, `absdiff_max`, `absdiff_mean`, `atten_max`, `atten_max_n`, `atten_mean`, `compress`, `cls_maxdiff`, `same_classification`, `re.*`; `<o>.re.VPC_re_minus_VPCstar`; `re.auc_diff_max`, `re.cls_diff_max`; in the arrays re the field `p_re`), a re.* key in neither pattern fails; `PRINTED`, the specs of the 19 glmer keys that the full report and its tables print (the report sheet prints none, `p_re` is only drawn), taken from the keys file of the golden VT full report and checked by `test_readme` against the keys files of its run. `test_results` applies the rule and prints the number compared, the number that differ, the largest relative difference and the keys that differ |
| b | `setup.sh` installs poppler-utils when `pdftoppm` is absent; the README lists it among the system requirements; `run_analysis.py` checks, at the start of a run that makes the PDF, that `pdftoppm` and Playwright's Chromium are present, and stops with a clear message before the analysis | `setup.sh`, README "System requirements", `run_analysis.check_pdf_tools()` (logged under Toolkit) |
| c | Pin the tested Python packages with == in `requirements.txt` at the versions of `TEST_REPORT.md`; if a pin does not install on the runner, report it instead of loosening it | numpy 2.5.3, scipy 1.18.1, pandas 3.0.5, matplotlib 3.11.2, openpyxl 3.1.5, PyYAML 6.0.3, python-docx 1.2.0, playwright 1.63.0 |
| d | Claude may dispatch the golden job on `build/v1.0.0` whenever needed until the release, and reports each run with its ID, its commit and its counts | |

`tests/run_tests.py` prints the NOTE lines of each test into the log and `TEST_REPORT.md` (the glmer comparison of
`test_results`). The rule of decision a, checked by hand on planted values: the runner's `tau2` and `icc_latent` pass
(largest relative difference 1.6e-7); a relative difference of 1e-4 fails rule (2); 12.344999 against 12.345001 printed
with 2 decimals fails rule (1); a re.* key in neither pattern fails.

**The tests on `99c090a`.** Here, with the ESS table: 14 of 14 passed (`TEST_REPORT.md`, clean tree). GitHub Actions,
golden run 44910618353 (workflow_dispatch, decision d) on `99c090a`: fast job passed (the pinned requirements install
on the runner); golden job passed, 11 passed, 0 failed, 3 skipped (golden ESS: the table was not supplied, with the
reason). `golden_vt/test_results` on the runner: of the 637 scalars of the VT file compared, 537 identical with ==
(the 44 simple-means re.* keys included) and 100 glmer values; with the 544 values of `p_re` in the arrays, 644 glmer
values compared, 36 of them printed in the reports, 598 differ from VT (54 scalars and 544 array values), largest
relative difference 3.2e-6 (`tr.re.area.absdiff_max`), 0 beyond 1e-5, 0 changed at the printed precision. The 54
differing scalars are the number of run 44905918253, and on the runner every scalar outside the glmer pattern is
identical, so the differences of that run were glmer values. `readme_run/test_readme` passed 5 of 5 on the runner,
including the check of the printed precision. The condition of the step 3 approval is met.

## Next step as of 2026-11-21, after golden run 44910618353 (build chat 5), superseded

**Step 4 STOP**: Johan reviews the rendered golden VT full report (Markdown and Word) and report sheet of `99c090a`,
sent in the chat and not committed, with the changes listed under "Step 4, prepared". After his approval, and any
change it brings: all tests again with the ESS table on the final commit, `TEST_REPORT.md` and the test lines of the
release notes regenerated, the fast and golden jobs passed on that commit, then the release (step 5) from
`docs/design/release_checklist.md`.

## 2026-11-21. Step 4 STOP: Johan's review and decisions; the scope of v1.0.0

Johan reviewed head `ee3f128` (USER): it differs from `99c090a` only in the records; golden run 44910618353 as
reported; his rerun on `ee3f128` gave 11 passed and 3 skipped, and 0 of the 644 glmer values differed from VT on his
machine; the rendered golden VT full report and sheet carry the five wording points and decision d.

Decisions at the step 4 STOP (USER, Johan, 2026-11-21):

| | Decision | Done |
|---|---|---|
| 1 | The layout and the wording rules of the full report and the report sheet are approved; the 95% intervals of the stratum shares on page 1 of the sheet stay | |
| 2 | The heading of Question 2 takes its words from the spec: "Do the <areas> only shift the share of <plural case words>, or do they also change the sociodemographic differences?" when every outcome has the same plural case words, else "the level of the outcome"; never the outcome label, never "the level of <case words>" | `hub/report_full.py` F6, `q2_level()`; the heading of each test spec below |
| 3 | The README says what a rerun reproduces | README, before "Tests" |
| 4 | On the runner, the largest relative difference of a glmer value was 3.2e-6, for `tr.re.area.absdiff_max`, a difference of two close values, about a third of the tolerance. If a later run on another machine exceeds 1e-5 for such a key while nothing changes at the printed precision, the rule stops the run and Johan decides then. The tolerance is not changed now | Recorded here |
| 5 | The next step of the build log lets a new build chat take over step 5 after Johan's merge and release | "Next step" below |

### The scope of v1.0.0 (Johan, 2026-11-21)

Principle (USER): the hub serves any binary outcome of any indicator; where an analysis departs from what v1.0.0 is
built and tested for, the analysis chat asks the user before the spec is locked, and the toolkit refuses or warns with
a message that names the question; nothing is done silently; gaps found in the first real analyses (first the ST
project on waiting times in primary care) are fixed by a build chat in later versions.

| Item | Change | Test |
|---|---|---|
| A. Report language | `hub/spec.py` V1: `report_language` other than `en` refused with the question; template and request say English only | `tests/unit/test_scope.py` |
| B. Direction | V2: `outcomes[].higher_is_worse` required and must be true, else refused with the question (which unfavourable case is analysed instead); every test spec and the template carry it | `test_scope.py` (false, missing) |
| C. Area level | V3: fewer than two areas refused with the question of the area level | `test_scope.py` |
| D. Many areas or strata | V5: `spec.scope_warnings()` (tested ranges 3 to 25 areas, 2 to 12 strata, 1 to 2 outcomes) writes a warning with its question into the analysis log of `run` and the draft spec of `stage1`; not a stop. The stress case below | `test_scope.py` (26 areas, 24 strata, 3 outcomes; VT and Malmö none), `tests/stress/test_stress.py` |
| V4 | The existing refusals of `period.pooled: false` and of a primary handling other than complete case now name their questions | `test_scope.py` |
| E. Scope table | README "Scope of version 1.0.0": what v1.0.0 does, the tested ranges, what it refuses and warns, what is untested, and what happens to H2 to H6 without masked cells (not run, `golden_vt/test_sensitivity.py`) or without published margins (the build stops, B10, `synthetic/test_synthetic.py`; a handling without its one-way margin stops, M6) | |
| B10 (found for E) | A long table with masked cells and no published margins crashed with a `KeyError` in `hub/build_strata.py`; it now stops at once with a message that names the question of the margins | `test_synthetic.py`: the long table without its margins (22 checks) |
| D9 (found by D) | See the stress case | `test_stress.py` |
| G. Questions | Nine questions of the scope in `templates/request_template.md` ("Questions of the scope of v1.0.0"), each with what v1.0.0 can do, and a paragraph in `docs/design/project_instructions.md` (changed; Johan pastes it into the hub project) | |
| H. Gaps after the release | README "After the release: a gap found in an analysis"; the lock records `toolkit_version` (VERSION) beside the commits | |

**B: the sentences and terms of the reports that depend on the direction.** Question 6, heading (full report and
sheet): "a strategy directed at the high-risk strata"; its text in the full report: strata "classified as high risk",
"classified as low risk", "false negatives", "false positives"; the sheet's answer to Q6: "High-risk strata, at or above
the overall share", cases that "arose in strata below the overall share"; the note of Table 6: "High-risk strata are
those at or above the overall share"; the note of Table SI-5: "H3 and H4 = extreme allocations, low-risk or high-risk
strata first"; Table S1: "Strata classified as high risk"; the engine's sensitivity, specificity and positive
predictive value of that classification; the colour map of Figures 3b and 3c (RdBu_r: red for a share above the
expected, read as worse). Neutral and unchanged: the floor reading ("the share cannot fall further"), "raised" and
"lowered" by standardisation, "Where are cases common?".

**F: further assumptions from VT or ESS, and how v1.0.0 treats each.**

| Assumption | Where | Treatment |
|---|---|---|
| No stratum below `settings.minn` (ESS smallest 13, VT and Malmö none below 10) | `hub/derived.py`, from SI-2c of ESS | Refused with a question (D9); the fix is proposed below |
| Published area totals, national totals and one-way margins whenever cells are masked (Socialstyrelsen) | `hub/build_strata.py`, `hub/sensitivity.py` | Refused with a question (B10, M6); asked |
| The floor of the scale is treated (expected share below 0%), not a ceiling (above 100%): low-prevalence outcomes | `hub/derived.py` reading | Documented (README "Untested"); asked (shares near 100%) |
| The pair of the most evident modifications over the first dimension with two categories (ESS: sex) | `hub/derived.py` D5 | General, with `twin_dimension` and the statement that no pair is formed; asked in the request |
| The editorial rule of the most evident modifications: four in the top stratum and two in its twin, beyond 1.96 SE, n of 30 or more | `hub/derived.py` | General rule, documented in the code and the full report |
| Small stratum at n below 30 in the figures and ranges (ESS) | `settings.small_stratum` | Default, asked in the request (settings) |
| Classification threshold at the crude overall share (ESS Q6) | engine, `hub/spec.py` defaults | Default, documented, asked in the request (settings) |
| The bands of coAUC* and coAUC on the sheet (ESS) | `hub/report_sheet.py` | General (method) |
| The anomaly rule for record-system changes (VT: share of the national total against the area's median) | `settings.anomaly` | General with thresholds; asked (known breaks in reporting) |
| The masking handlings H2 to H6 designed for Socialstyrelsen's masking | `hub/sensitivity.py` | Documented (README); not run without masked cells |
| Three example areas for Figure 2 and Table 3 | `figures.examples` | Asked in the request |
| Survey weights only from records or stratum tables with weight sums (ESS SI-3) | `hub/ingest.py`, `hub/sensitivity.py` | Documented (README) |
| The layout of the sheet and the figures for up to 25 areas, 12 strata, 2 outcomes | reports | Warned (V5); asked |
| glmer converges (nAGQ 7) for the random-effects comparison | `hub/re_compare.R` (ESS SI-4b) | Documented as untested on sparse designs |
| The Socialstyrelsen export layout | `profiles/socialstyrelsen_sdb.yaml` | Profile-specific; a new source gets a new profile in stage 1 (project instructions) |
| English reports; a higher share worse; at least two areas; pooled periods; complete case | `hub/spec.py` | Refused with questions (V1 to V4) |

**D: the stress case** (`tests/stress/test_stress.py`; data generated by the script with seed 2026, not committed):
60 areas, sex 2 by age group 4 by education 3 (24 strata), three outcomes, level publication, B 200.

1. As first generated (individuals per stratum from 8), the run crashed with an `AssertionError` in `hub/derived.py`:
   the identity between the standardised Tjur reading and the engine's uncorrected VPC\* failed. Cause: the engine
   leaves strata with n below `settings.minn` (10) out of every measure that counts strata ("one rule, no exceptions",
   engine v1.6.2), while `hub/derived.py`, taken from SI-2c of ESS, uses every stratum; ESS, VT and Malmö have no
   stratum below 10, so the difference never showed. This is a disagreement between an ESS program and the engine,
   so, under the rules of the build prompt and Johan's instruction for D, the build stops before the final run and
   reports it. Done now: the run stops before the derived quantities with a message that names the question (D9),
   tested by the stress case. Not done: applying the rule of the engine in `hub/derived.py` (proposal P7).
2. With individuals from 10 (strata below 30 but none below 10), the run passes the three checks: full report 3,820
   key rows, 3,068 numbers in the text, all from keys; figures 20, 82,398 values drawn, 14,607 labels printed, 1,266
   small strata checked, 0 failures; report sheet 282 keys, 13,494 marks, 34 axis labels and band limits, 0 failures.
   The analysis log holds the three scope warnings. Run time 3 min 46 s here (the glmer fits of level publication).
3. Layout (not changed, as instructed): the report sheet runs to 5 pages in place of 2 (the area panel of 60 areas
   and the 24 stratum panels of "Where are cases common?" flow onto pages 2 to 5, and the stratum labels of three
   dimensions are clipped at the left); Figure 3b (60 rows by 24 columns) is legible but small; Figure S2 (24 panels
   of 60 spokes) is crowded and its area labels overlap.

Proposals for many areas and strata (none built):

| | Option | Work |
|---|---|---|
| P1 | Sheet: the areas as an unlabelled distribution with the highest and lowest k named, and the stratum panels limited to the highest and lowest k strata; the keys and mark checks follow | About 1 build day |
| P2 | Sheet: wrap or abbreviate long stratum labels (the clipping appears with three dimensions, possibly below 12 strata) | Half a day |
| P3 | One sheet per group of areas (`area.group`) within one analysis, each with its keys and checks | 1.5 to 2 days |
| P4 | An option "full report only": the package without the sheet, its checks skipped and the log saying so | Half a day |
| P5 | Figure S2 beyond about 25 areas: a dot plot per stratum with the areas sorted by EAR, or S2 only for the strata of Question 2 | About 1 day, with the figure checks |
| P6 | Heatmaps 3b and 3c beyond about 40 areas: split over panels, or the areas ordered by EAR | Half a day to 1 day |
| P7 | Not layout: the minn rule of the engine in `hub/derived.py` (a quantity that counts strata uses n of minn or more, one that counts individuals uses all), with a hand-computed test with small strata; no golden value changes | About 1 build day |

**Decision 2: the heading of Question 2 as rendered** (every full report of the test suite; each passed the check of
the full report): golden VT "Do the regions only shift the share of long waits, or do they also change the
sociodemographic differences?"; golden Malmö "... only shift the level of the outcome ..." (its outcomes have different
case words, users and private choices); S8 toy, the three known-structure cases and the stress case "... the share of
cases ..."; synthetic long table "... the share of events ..."; synthetic microdata "Do the regions only shift the share
of respondents in poor health, ...".

**Scope B, golden Malmö:** its second outcome (a private general practitioner chosen) is "not a judgement" of
direction in the preprint; the spec now carries `higher_is_worse: true` with a comment, since v1.0.0 requires it and
the golden test reproduces the preprint, which classifies its strata as for the first outcome. For Johan to confirm.

**All tests here on the changes** (ESS table supplied, scratch report): 16 of 16 passed, among them `unit/test_scope`
(11), `synthetic/test_synthetic` (22) and `stress/test_stress` (3).

## Next step as of 2026-11-21, after the scope work (build chat 5), superseded

**Stopped before the final run**, as Johan instructed for D: the stress case crashed on strata below `settings.minn`
(D9 and P7 above). Johan decides: (a) v1.0.0 keeps the refusal with its question (D9) and P7 follows in a later
version, or (b) P7 is built before the final run. The layout findings of the stress case are reported and not
changed. After his decision: all tests with the ESS table on the final commit, `TEST_REPORT.md` and the test lines of
the release notes regenerated, the fast and golden jobs passed on that commit (golden dispatch, decision d), the
release checklist filled in with the target commit, and the report to Johan.

### Taking over step 5 after Johan's merge and release (decision 5; carried into the current "Next step" at the end)

Done by then: steps 0 to 4 of the build prompt; `smaihda` v1.9.0 (`6daa022`) and v1.10.0 (`1ec2dc4`) released by Johan
on 2026-11-20 and public; `smaihda-hub` tested and its release prepared in `docs/design/release_checklist.md` (tag
`v1.0.0`, target commit, title, notes, attachments). Johan performs, in the GitHub web interface: the merge of pull
request #1 (`build/v1.0.0` into `main`) with a merge commit, and the release `v1.0.0` on the target commit. A new build
chat then:

1. **Checks** and records in this log: the tag `v1.0.0` points to the target commit of the checklist; `main` contains
   the target commit and every tagged commit of both repositories (`git merge-base --is-ancestor`); the submodule
   `engine/` on `main` pins `1ec2dc4`; the notes of the release equal `docs/design/release_notes_v1.0.0.md` at the
   target commit and hold no "TO FILL"; the attachments `MANIFEST.sha256`, `KEYS.md` and `TEST_REPORT.md` equal those
   files at the target commit; the golden job of GitHub Actions ran on the tag and passed; `smaihda-hub` is private
   (no Zenodo archive until it is public).
2. **Writes the project documents of step 5.2** in the hub project: `claude/00_START_HERE.md`, `claude/HUB_rules.md`,
   `claude/HUB_changelog.md` (hub tag and commit, engine tag and commit, default settings, the test results one line
   each, the untested paths), `claude/HUB_registry.md` (header row only) and `claude/HUB_request_template.md` (the
   request template of the release, with its questions of the scope). Johan pastes `docs/design/project_instructions.md`
   of the release into the project instructions.
3. **Commits the step 5 record of this log** on a new branch from `main` (the tag stays on the release commit), through
   a pull request that Johan merges.
4. **Reminds Johan** to remove the build inputs from the project files of the hub project, the VT package in
   particular, since it holds the locked results of an unpublished study. The ESS stratum table stays (the golden ESS
   tests need it, and it is never committed).

## 2026-11-21 and 22. Build chat 6: Johan's review of 7d11c9b; P7, the benchmark and P2 built

Built on 2026-11-21 in commits `d43bd2c`, `a9bca43` and `b4e9472` (pushed; the fast job passed on each). The session
stopped before this section and the final run were committed; it was resumed on 2026-11-22 from the build branch and the
draft of this section, and the changes of 22 November are listed under "Found on the way".

Johan checked `7d11c9b` against the report of build chat 5 (USER): the commit holds the scope of v1.0.0 as described;
golden run 44935997974 on `7d11c9b` passed (fast passed; golden 13 passed, 0 failed, 3 skipped for ESS, among them
`unit/test_scope` 11 of 11 and `stress/test_stress` 3 of 3; the glmer values as before). His rendering of the golden
Malmö report sheet from `7d11c9b` (25 areas, 3 dimensions, 12 strata, inside the tested ranges) clipped the stratum
labels at the left ("en, 35–44, Low income") and the outcome labels of the band scale ("otropic medication").

Decisions (USER, Johan, 2026-11-21): Johan wants the hub as complete as possible in v1.0.0.

| | Decision | Done |
|---|---|---|
| 1 | P7 now, before the final run: a small stratum is a stratum like any other, shown with its own share and (wide) interval and counted wherever a measure counts individuals, and left out only where the engine leaves it out; no golden value may change | `hub/derived.py` D10, below |
| 2a | Malmö: `higher_is_worse: true` with its comment confirmed; question 2 of the request template says that an outcome whose direction is not a judgement is worded in v1.0.0 as a share where higher is worse, the analysis chat tells the user and records it, and neutral wording is a request for a later version | `tests/golden_malmo/spec.yaml` unchanged; request template |
| 2b | Benchmark (target) per outcome in v1.0.0 | Spec V6, results R15, full report F8, sheet S10, check C16, below |
| 2c | P8 recorded as a request for v1.1.0 | Below |
| 3 | P2 now, since the clipping occurs inside the tested ranges | Sheet S9, `check_sheet_layout()`, below |
| 4 | P1 and P3 to P6 are not built in v1.0.0; they stay as requests, decided when the data of the ST project show what is needed | Below |
| 5 | One section named "Next step", the current one, at the end; the earlier ones renamed | Five earlier sections renamed "Next step as of ..., superseded" |

### P7: strata below `settings.minn`, by the rule of the engine

The rule of the engine (`engine/python/S2_File_smaihda_python.py`, note of v1.6.2): a measure that counts cells applies
minn, a measure that counts individuals uses every cell. In the engine, `decompose()` (its size-standardised block),
`auc_std()`, `auc_area_std()`, `auc_area_ear()` and `three_way()` keep the cells with n >= minn; the weighted (crude)
partition, `auc()`, `auc_area()`, `classify()` and `deviations()` use every cell. `hub/derived.py` (adaptation D10) now
follows that rule measure by measure: the quantities that give every stratum the same weight use the strata with
n >= minn, every other quantity uses every stratum. Nothing else is left out. Wherever no stratum is below minn (ESS,
VT, Malmö, the synthetic cases) every value is the one before: the restriction selects every element in the same order,
and the golden tests compare with == (results below).

How a stratum below minn enters, per measure:

| Measure or quantity | A stratum below minn | Program |
|---|---|---|
| Its own share and Wilson interval (`cells.p`, `p_lo`, `p_hi`) | Shown | engine `per_cell`, `wilson_vec` |
| Crude shares of the areas with their intervals, and their range (Question 1) | Counted | `derived.py` |
| Pooled shares of the sociodemographic strata with their intervals, and their range (Question 1) | Counted | `derived.py` |
| Range of the stratum shares of Question 1 (`d.cell_large_min`, `max`) | Counted if n >= `small_stratum`, as every stratum | `derived.py` |
| Crude partition (VPC area, VPC A-SD, GCCI) and the crude Tjur reading | Counted | engine `decompose()` (weighted block); `derived.py` |
| coAUC of the strata and of the areas | Counted | engine `auc()`, `auc_area()` |
| Classification at the overall share (high-risk strata, sensitivity, specificity, PPV, false negatives and positives; Question 6) | Counted | engine `classify()` |
| Deviation from the crude share of its area (`d`) and its Wilson-shift flag (Step 4, `dev_crude_*`) | Counted | engine `deviations()` |
| Diagnostics of B.0 (K, smallest, median and largest stratum, strata below 10, below `small_stratum`, without cases) | Counted | `derived.py`, engine |
| p\*, the plain mean of the stratum shares | Left out | engine `pbar_s`; `derived.py` |
| EAR of each area, area ARD\*, composition gap and the counts of areas raised and lowered | Left out of the mean | engine `auc_area_ear()`; `derived.py` |
| Size-standardised partition, uncorrected and corrected (V_A_s, V_SD_s, V_I_s; VPC\* of the area and of the A-SD strata) | Left out | engine `decompose()` |
| coAUC\* of the strata and of the areas, coAUC\*EAR | Left out | engine `auc_std()`, `auc_area_std()`, `auc_area_ear()` |
| CCI, G, CMI | Left out | engine `three_way()` |
| Its stratum ARD (Δ), modification component (γ) with its SE and flag, expected share, floor, reading, deviation from the EAR, γ' | Null in `cells` (`below_minn` true) | `derived.py` |
| The shared stratum ARD component (δ) of its sociodemographic stratum | Shown on its row; the mean over the strata of that stratum with n >= minn | `derived.py` |
| Summaries of the decomposition: ranges of δ and γ, γ beyond 1.96 SE (out of K_std, chance 5% of K_std), floor strata and their share of V_CMI, mean squared γ and the stratum of Question 2, the most evident modifications, the correlations, the deviations from the EAR (out of K_std) | Left out | `derived.py` |
| Uncorrected shares `std_unc_*`, the crude chain of SI-B B.1 (`crude_chain_*`, δ', γ'), the standardised Tjur reading | Left out | `derived.py` |
| Sensitivity analyses, bootstrap comparison, cluster bootstrap | By the engine's rule, as above | engine (`sensitivity.py`, `bootstrap_compare.py`) |
| Random-effects comparison (S4 Text) | Counted (glmer on every stratum) | `re_compare.R` |
| Stata validation kit | By the engine's rule (`minn()` of `smaihda.ado`) | `stata_kit.py` |

How a stratum below minn is shown, per table and figure:

| Table or figure | A stratum below minn |
|---|---|
| Tables 1, A, B, SI-3 | Counted with its individuals |
| Table 2, 4, 5 | Formulas and bands only |
| Table 3 and Figure 2 (examples) | Never shown: an example area whose stratum of Figure 2 or Table 3 is below minn stops the run with its question (`build_results.py` R14), since both show the decomposition of that stratum |
| Table 6 | The count of Question 2 is out of K = K_std; where a stratum is below minn, the note defines K as the A-SD strata with at least minn individuals, those of the size-standardised decomposition, and otherwise as the occupied strata (`tables.py` T9) |
| Figure 1 | Counted |
| Figure 3a | Drawn by its share under the rule of `small_stratum` (left out below it; drawn when `small_stratum` <= n < minn) |
| Figures 3b and 3c | Hatched, no value (it has no stratum ARD and no modification component), with a dotted outline when below `small_stratum`; the legend names the hatch; the counts of the captions are out of K_std (`figures/common.py` G6, `heatmaps.py` H4) |
| Figure S1 | Drawn (deviation from the crude share), outlined below `small_stratum` |
| Figure S2 | Its spoke left out (no expected share), recorded (`figS2_radar.py` S5) |
| Figure S9 | Drawn (random effects), hollow below `small_stratum` |
| Report sheet, page 1 | Strip plots by the rule of `small_stratum` (shares); the EAR of its area from the strata with n >= minn |
| Report sheet, page 2 | Question 2 counts out of K_std (`report_sheet.py` S11); Question 6 counts every stratum |

`hub/check_report.check_figures()` checks the records of the strata below minn as it checks the small strata (C15): each
recorded stratum is below minn and treated by the rule, every such stratum is recorded in Figures 3b, 3c and S2, and
the full report holds the sentence of the rule. The phrase "fewer than / at least <minn> <unit>" is set aside in the
number check as the phrase of `small_stratum` is (C17).

The sentences of the full report, by rule from keys (the hand-computed case of `tests/minn/test_minn.py`, minn 10,
small_stratum 15):
- Data and strata: "1 of the 9 strata holds fewer individuals than the minimum size of the engine, minn = 10 (5
  individuals). As in the engine, it is left out of the measures that give every stratum the same weight: the
  size-standardised variance partition (VPC\*), the coAUC\* and the coAUC\*EAR, the EAR of the areas and the area ARD\*,
  the shared stratum ARD components and the stratum ARD modification components, and the CCI, G and CMI. It enters,
  with its own share and Wilson interval, every measure that counts individuals: the crude shares of the areas and of
  the sociodemographic strata, the crude VPC, the coAUC and the classification of Question 6. 2 of the 9 strata hold
  fewer than 15 individuals (settings.small_stratum). They are not drawn in Figure 3a or in the strip plots of the
  report sheet, and they are left out of the range of stratum shares of Question 1 and of the most evident modification
  components of Question 2." Without a stratum below minn: "No stratum is below the minimum size of the engine, minn =
  10." (unchanged).
- Methods: "The minimum stratum size of the engine is minn = 10: a measure that gives every stratum the same weight
  uses the strata with at least minn individuals, and a measure that counts individuals uses every stratum (smaihda,
  note of version 1.6.2)." Then the sentence of the small strata as before and, where a stratum is below minn:
  "Strata with fewer than 10 individuals, which have no stratum ARD, modification component or expected share, are
  hatched in Figures 3b and 3c and left out of Figure S2."
- Question 1 gives the range that the small strata are left out of, as the ESS text does: "Among the A-SD strata with
  at least 15 individuals, the share ranged from 10.0% (in group 1 in Area A) to 40.0% (in group 3 in Area A)."
- Captions of Figures 3b and 3c, where a stratum is below minn: "Hatched: strata with fewer than 10 individuals, which
  have no stratum ARD (minn)." and "... which have no modification component (minn)."

D9 kept for the case the fix cannot handle: an area in which no stratum reaches minn has no EAR, and a
sociodemographic stratum that reaches minn in no area has no shared component, so the size-standardised decomposition
does not exist for them. The build stops with a message that names the question (lower minn, merge categories, or
leave the area out), at the STOP of stage 1, before the spec is locked (`build_strata.py` B11; `derived.py` keeps D9 as
a guard). Found while testing: with the check only in `derived.py`, the R twin met the case first and failed on NA.

Found on the way and fixed (USER decisions of item 1 apply; no golden value changes):
- F9: Question 2 without a pair said "has more than two categories", a number word that the check refuses; now "is not
  binary". Every earlier test spec had a first dimension of two categories.
- N6 (`check_numbers.py`): the day of the extract date, written as a date on the report sheet ("21 November 2026"), was
  not allowed in check 4 of the sheet; VT, Malmö and the synthetic cases passed only because a stored value equalled the
  day.
- F10 and T10 (2026-11-22, `report_full.py`, `tables.py`): with one period (a cross-section: Malmö, the microdata case,
  the hand-computed case of minn) the full report wrote "1 tables pooled", "The tables are pooled, ..." and, in the
  note of Table A, "... of the 1 tables" and "The pooled design treats the tables as repeated observations ...". With
  one period the data section now closes with "from a single <period>" and leaves out the sentences on pooling, as the
  report sheet already did (S8). With every area-period reported it writes "All n <area>-<periods> were reported" in
  place of "Of the n <area>-<periods>, 0 were not reported by the <area>".
- F7 completed (2026-11-22): where no stratum is below small_stratum, the data section says so ("No stratum holds fewer
  than 30 individuals (settings.small_stratum)."), as it says for minn.
- Request template and README (2026-11-22): question 10 and the README row "Small strata" said that a stratum below
  small_stratum enters every measure; they now add "unless it is also below minn" ("and at least minn" in the README).
  Questions 1 and 8 got the full stop after their bold heading that the others have.

Tests of P7:
- `tests/minn/test_minn.py` (new, fast), in the manner of the S8 toy: a 3 by 3 table with one stratum of 5 individuals
  (below minn 10) and one of 10 (below small_stratum 15), run at level publication, every value computed by hand with
  exact fractions: 39 scalars and 97 array values within 1e-9; 11 identities with the engine (p\*, the standardised and
  the crude Tjur readings against the uncorrected VPC\* and the crude VPC, the uncorrected CCI share and the G plus CMI
  shares against V_A_s and V_SD_s of `decompose()`, the shares summing to 100, the coAUC\*EAR of the derived EARs against
  the engine's, K_std and N_excl, the classification and Step 4, CCI + G + CMI = 100, the stratum below minn classified
  high risk with every stratum); the records of the figures and the sentences of the full report; minn = 1 puts every
  stratum in every measure (the same hand computation on nine strata, 39 and 99 values); example areas below minn stop
  the run (R14); minn = 25 stops the build with the question (B11). 24 of 24.
- `tests/stress/test_stress.py`: the variant from 8 individuals (3, 3 and 5 strata below minn in the three outcomes) now
  runs to the end, at level publication with the PDF, with every check passed; its derived quantities apply the rule
  (K_std and N_excl equal the engine's, a null decomposition exactly below minn), its figures hatch or leave out each of
  the 11 strata in Figures 3b, 3c and S2 (33 records), and its full report states them per outcome.
- `tests/golden_vt/test_engine.py`: the three new derived scalars (K_std, n_below_minn, N_below_minn) have no VT
  counterpart and are checked against the engine (K_std, K_all minus K_std, N_excl); every other value is compared with
  == as before.

### The benchmark (decision 2b)

- Spec (`hub/spec.py` V6): `outcomes[].benchmark`, optional, with `value` (a share from 0 to 100, percent, for the
  analysed case, met at or below it) and `source` (in words); `published` (`value`, `wording`) where the benchmark was
  stated for the published direction, and then `value` must be 100 minus `published.value`. Refused at locking: a value
  outside 0 to 100 or not a number, no source, an unknown field, an incomplete `published`, a value not converted (with
  the question "which value applies to the analysed case?").
- Results (`build_results.py` R15): `<o>.bm.value`, `bm.published`, `bm.source`, `bm.diff` (overall share minus the
  benchmark), `bm.diff_abs`, `bm.met`, `bm.areas_crude_met`, `bm.areas_ear_met`, `bm.strata_met` (at or below, with a
  tolerance of 1e-9 points for the floating point); in the catalogue and `KEYS.md`.
- Analysis log (`run_analysis.py`): a row "Benchmark" with the value, the source and, where given, the stated value with
  its wording and the conversion.
- Full report (F8), by rule from keys. Data and strata, after the smallest stratum: "The benchmark is a share of
  respondents in poor health of at most 35.0%, met at or below it, from <source>. It was stated for the published
  direction as 65.0% and is converted to the analysed case as 100% minus that value." Question 1: "The overall share met
  the benchmark of 35.0%: it lay 3.9 points below it. Of the 6 regions, 4 met it by their crude share and 4 by their
  EAR, and 30 of the 48 A-SD strata by their share." When not met: "The overall share did not meet the benchmark of
  20.0%: it lay 0.5 points above it. Of the 7 areas, 3 met it by their crude share and 3 by their EAR, and 42 of the 80
  A-SD strata by their share." At the benchmark: "The overall share lay at the benchmark of X%, which meets it."
- Report sheet (S10): a solid green line in the panel of the outcome on page 1, beside the dashed line of the overall
  share, its label "Benchmark 35.0%" on a row of its own above the panel; the legend item "Benchmark, met at or below
  it"; Question 1: "The benchmark, at most 35.0%, was met overall and in 4 of 6 regions." or "The benchmark, at most
  20.0%, was not met overall, and was met in 3 of 7 areas."
- Check (C16, `check_sheet()`): the line carries the key `<o>.bm.value` and is checked like every mark (value and
  position); each panel of an outcome with a benchmark has exactly one, the stored value equals the spec, and an outcome
  without a benchmark has none.
- Tests: `unit/test_scope` (8 new checks of V6); `synthetic/test_synthetic` (the long table with a benchmark stated for
  the analysed case, not met; the microdata with one stated for the published direction and converted, met; keys,
  comparisons recomputed from the arrays, full report, sheet, analysis log); `planted_errors` (a benchmark typed in the
  text in place of its key, a benchmark line that differs from the spec, a panel without its line, each caught, with two
  clean controls). The golden specs have no benchmark, so no golden value changes.
- Templates: the spec template (`benchmark`), the request template (question 2 and a column of the outcome table), the
  README scope table, the project instructions.

### P8: benchmark and strategy (request for v1.1.0)

Recorded as a request (USER, Johan, 2026-11-21), with the ST project (waiting times in primary care) as the first
case: the scenario of Öberg 2025 (AIHDA), which combines whether the benchmark is met with the band of the coAUC and
words a strategy of universal or targeted interventions. Left out of v1.0.0 because it puts recommendations into
automated reports and needs its own design.

### P2: the labels of the report sheet

`hub/report_sheet.py` S9: the width of every label of page 1 is measured with the advance widths of Carlito, the font
embedded in the PDF (`measure()`, with a margin of 3%). The label column of each panel is widened to the widest label
(area names, and stratum labels on at most two lines), up to 45% of the panel; stratum labels wrap at the comma between
two categories, and inside a category only when it does not fit on a line, with the band of a stratum made taller when
a label needs more lines; a heading wider than its panel wraps; the label of the overall share (and of the benchmark)
moves inside the panel at either edge. The band scale widens its label column to the widest outcome label (up to 60 mm,
wrapped beyond) and narrows the scale so that the value, band and area text fit at the right. Three panels are 57.3 mm
wide: at 58 mm, three panels and their two gaps ran 2 mm beyond the page (found by the new check on the stress case).

Check (`hub/check_report.check_sheet_layout()`, run by `run_analysis.py` whenever the sheet is rendered as PDF): in
Chromium (Playwright, print media), the box of every text of every SVG of the sheet must lie inside its SVG (the column
of its panel or the band scale) and inside the page, and the panel heads, legend items, headings, captions and notes
inside the page without overflow; a label outside is a failure of the report sheet. The layout is checked in the golden
VT, golden Malmö, synthetic (second structure) and stress runs, all with the PDF.

### Requests not built in v1.0.0 (decision 4)

P1 (sheet: the areas as a distribution with the highest and lowest named), P3 (one sheet per group of areas), P4 (full
report only), P5 (Figure S2 beyond about 25 areas) and P6 (heatmaps beyond about 40 areas) stay requests, described in
the section of the step 4 STOP above, decided when the data of the ST project show what is needed.

## 2026-11-22. Build chat 6: the final run

Tested commit `cbbe6e3` (the last change to the toolkit; `MANIFEST.sha256` regenerated and checked, 144 files). All
tests with the ESS stratum table supplied, working tree clean (`tests/run_tests.sh all`, 23 minutes): **17 passed,
0 failed, 0 skipped of 17**. Fast: `unit/test_keys` 38 of 38, `unit/test_scope` 19 of 19, `golden_malmo/test_malmo` 16
of 16, `synthetic/test_synthetic` 32 of 32, `minn/test_minn` 24 of 24, `s8_toy/test_toy` 47 of 47,
`planted_errors/test_planted_errors` 38 of 38 (27 planted errors caught, the swapped numbers warned, 10 clean controls
passed). Golden: `golden_vt/test_build` 47 of 47, `golden_vt/test_engine` 31 of 31, `golden_vt/test_sensitivity` 21 of
21, `golden_vt/test_results` 32 of 32 (644 glmer values, 0 differ from VT), `readme_run/test_readme` 5 of 5,
`stress/test_stress` 6 of 6 (both variants: every check of the reports passed, 334 and 340 labels of the sheet inside
their column and the page, 0 outside), `engine_version/diff_results` 0 changes, `golden_ess/test_programs` 5 of 5
outputs, `golden_ess/test_derived` 115 of 115, `golden_ess/test_weighted` 9 of 9. No golden value changed.

`TEST_REPORT.md` from `cbbe6e3` and the test lines of `docs/design/release_notes_v1.0.0.md` are committed in the
records commit that follows `cbbe6e3`; it differs from `cbbe6e3` only in `TEST_REPORT.md`, the release notes and this
log. GitHub Actions on `cbbe6e3`: the fast job passed (run 44996334481, push; 44996338718, pull request).

The records commit is `d32bac6` (`d32bac653132028a1acde4a0c415a64409ba72c2`), the target commit of the release.
GitHub Actions on `d32bac6`: run 44998169651 (golden dispatched by Claude, decision d), fast passed (7 of 7) and golden
passed: 14 passed, 0 failed, 3 skipped (the golden ESS tests, without the ESS stratum table), among them `minn/test_minn`
24 of 24 and `stress/test_stress` 6 of 6 (873 s on the runner); `golden_vt/test_results` 32 of 32 with 598 of the 644
glmer values differing from VT on the runner, the largest relative difference 3.2e-6 (`tr.re.area.absdiff_max`),
0 beyond 1e-5 and 0 changed at the printed precision, as in every earlier golden run (decision 4 of the step 4 STOP).
The artifact `TEST_REPORT-golden` could not be downloaded here (its storage host is not allowed by the session's
proxy); the counts are read from the log of the job. The push of `d32bac6` also passed the fast job (run 44998166434).

`docs/design/release_checklist.md` is filled in with the target commit `d32bac6`, the SHA-256 of the attachments and the
notes, and the steps for Johan, in the commit that follows `d32bac6` (the head of `build/v1.0.0`), which differs from it
only in the checklist and this log.

## Next step as of 2026-11-22, after the final run (build chat 6), superseded

State (2026-11-22, build chat 6): Johan's decisions of 2026-11-21 on `7d11c9b` are built, all tests pass from
`cbbe6e3` (17 of 17 with the ESS table), the fast and golden jobs passed on the target commit `d32bac6` (run
44998169651), and `docs/design/release_checklist.md` is filled in (sections above).

1. **Johan** reads the report of build chat 6 and, if he approves, performs in the GitHub web interface, following
   `docs/design/release_checklist.md`: the merge of pull request #1 (`build/v1.0.0` into `main`) with a merge commit,
   and the release `v1.0.0` on the target commit named there. If he does not approve, a build chat makes the changes on
   `build/v1.0.0`, reruns every test and fills in the checklist again with the new target commit.
2. **A new build chat** then takes over step 5:
   1. **Checks** and records in this log: the tag `v1.0.0` points to the target commit of the checklist; `main`
      contains the target commit and every tagged commit of both repositories (`git merge-base --is-ancestor`); the
      submodule `engine/` on `main` pins `1ec2dc4`; the notes of the release equal `docs/design/release_notes_v1.0.0.md`
      at the target commit and hold no "TO FILL"; the attachments `MANIFEST.sha256`, `KEYS.md` and `TEST_REPORT.md`
      equal those files at the target commit; the golden job of GitHub Actions ran on the tag and passed;
      `smaihda-hub` is private (no Zenodo archive until it is public).
   2. **Writes the project documents of step 5.2** in the hub project: `claude/00_START_HERE.md`,
      `claude/HUB_rules.md`, `claude/HUB_changelog.md` (hub tag and commit, engine tag and commit, default settings,
      the test results one line each, the untested paths), `claude/HUB_registry.md` (header row only) and
      `claude/HUB_request_template.md` (the request template of the release, with its questions of the scope). Johan
      pastes `docs/design/project_instructions.md` of the release into the project instructions.
   3. **Commits the step 5 record of this log** on a new branch from `main` (the tag stays on the release commit),
      through a pull request that Johan merges.
   4. **Reminds Johan** to remove the build inputs from the project files of the hub project, the VT package in
      particular, since it holds the locked results of an unpublished study. The ESS stratum table stays (the golden
      ESS tests need it, and it is never committed).
3. Requests for later versions, decided when the data of the ST project show what is needed: P1 and P3 to P6 (layout
   for many areas and strata, section of the step 4 STOP) and P8 (benchmark and strategy, v1.1.0, section of build
   chat 6).

## 2026-11-22. Build chat 7: Johan's review of 65c3feb; the wording of the generated sentences

Johan reviewed `65c3feb` (tested `cbbe6e3`, proposed target `d32bac6`) (USER). Confirmed: the commit chain, with
`d32bac6` and `65c3feb` changing only records; `hub.manifest --check`, 144 files and 0 problems; engine `1ec2dc4`; the
SHA-256 of the four release files equal to the checklist; golden run 44998169651 on `d32bac6` passed (glmer within the
rule, largest relative difference 3.2e-6); a full rerun in his review session on `d32bac6`, 14 passed and 3 skipped
(ESS). Read in the rendered outputs: both benchmark cases (direction, the conversion from 65.0 to 35.0, the line on
page 1), the minn sentences, the Malmö sheet and the stress sheets.

Decision (USER, Johan, 2026-11-22): one defect is fixed before the release. Some generated sentences assumed what a word
of the spec names. A case word names an event in some specs ("long wait", "event", "private choice") and a person in
others ("user", "respondent in poor health"), and a dimension may begin with a vowel. Rendered in the test outputs of
`d32bac6`, and caught by no check:

| | Sentence | Rendered in `d32bac6` |
|---|---|---|
| 1 | `hub/report_sheet.py`, legend of the band panel: "structure the risk of a {case singular}" | "the risk of a event" (second_long), "the risk of a respondent in poor health" (second_microdata) |
| 2 | `hub/report_sheet.py`, Question 4: "in a {dimc} pattern common to all {Ap}" | "in a income pattern" (S8 toy) |
| 3 | `hub/report_full.py`, Question 6: "Of the {U} without a {cs}" | "Of the persons without a event", "Of the individuals without a user" (Malmö), "Of the respondents without a respondent in poor health" |
| 4 | `hub/report_full.py`, Question 6: "Of the {cw}, x% arose in strata classified as low risk" | "Of the users, ... arose", "Of the respondents in poor health, ... arose" |

Asked (USER): (a) reword so that no article, verb or construction depends on what a word of the spec names, keeping the
meaning and the keys of each sentence (choosing "a" or "an" by the first letter is not sufficient); (b) search every
generator for further constructions of the kind, fix them in the same way and list them; (c) a test that renders the
sentences with the words of every test spec, a case word and a dimension beginning with a vowel and a case word naming a
person, and fails on an article before a word of the spec or on the four patterns, with a planted error and a clean
control; (d) the release procedure again. `docs/design/project_instructions.md` is not changed by the fix.

### The four sentences (a)

| | Now (keys unchanged) |
|---|---|
| 1 | "coAUC* gives every stratum the same size and shows how strongly {area and dimensions} structure the share of {case words}", by the rule of the heading of Question 2 of the full report (F6): "the level of the outcome" when the outcomes of the sheet do not share their case words (Malmö). The second sentence of the legend reads "identify the {case words}" (was "identify the {units} with {case words}") |
| 2 | "in a pattern of {dimensions} common to all {areas}", and for the CMI "in patterns of {dimensions} specific to each {area}" |
| 3 | "Of the non-cases, x% were in strata classified as high risk (false positives, FP of non-cases)" |
| 4 | "Of the {case words}, x% were in strata classified as low risk (false negatives, FN of cases)" |

### Further constructions found (b)

Found by running the second-structure long table and microdata, the golden Malmö case and the hand-computed case of minn
with a sentinel word for every word of the spec (unit, case words, area, period, dimensions; singular and plural), and
reading every sentence of every output that holds one (full report, report sheet, data report, analysis log,
HANDOFF.md, the CSV and text outputs, the Stata kit), and by reading the code of the figures.

| Kind | Where | Was | Now |
|---|---|---|---|
| Article before a word of the spec | `hub/report_full.py`, data section (`an()`) | "Where every cell of a region-month was visible, the strata added up to the published margin in x of y region-months" ("an European country" by the first letter) | "The strata added up to the published margin in x of the y {area}-{periods} where every cell was visible". `an()` removed |
| Article before a word of the spec | `hub/report_full.py`, caption of Figure 3a (`an()`) | "each dot is an area within a sociodemographic stratum" | "a dot for each {area} within a sociodemographic stratum", as on the report sheet |
| A verb or construction that assumes a person or an event | `hub/report_full.py`, Question 3 (Tjur) | "the {units} with {case words} lived in strata ... than that of the strata of the {units} without" ("the contacts with long waits lived", "the individuals with users") | "the {case words} were in strata ... than that of the strata of the non-cases" |
| Same | `hub/report_full.py`, Question 5 | "classified the {units} with {case words}" | "separated the {case words} from the non-cases" |
| Same | `hub/report_full.py`, data section | "holds n {units} with c {case words}" ("individuals with users") | "holds n {units} and counts c {case words}" |
| Same | `hub/report_sheet.py`, Question 1 | "x% of {units} were {case words}" ("of persons were events") | "The overall share of {case words} was x%" |
| Same | `hub/report_sheet.py`, Question 6 | "The other x% of {case words} arose in strata below the overall share" | "... were in strata below the overall share" |
| Words of a stratum after a preposition or a verb (a category text may be a noun, "men", or a qualifier, "with high income", "in group 1") | `hub/report_sheet.py`, Questions 1 and 2 | "from 10.0% in in group 1", "from 10.0% in with high income", "The departures were largest for in group 1" | "from 10.0% (in group 1)", "The departures were largest in the stratum (in group 1)" |
| Same | `hub/report_full.py`, Question 2 | "largest in in group 1", "the stratum that differs from it only in sex is women aged ..." , "among in group 1 in Area A" | "largest in the stratum (...)", "Its pair, which differs from it only in {dimension}, is the stratum (...)", "in the stratum (...) in {areas}" |
| A form derived from a word of the spec | `hub/report_full.py`, methods | "counts every {plural without its last s} once" ("every people" for people) | the singular of the spec |
| Same | `hub/tables.py` (Tables 1, 2, 6, A, S1), `hub/figures/fig1_flow.py`, `hub/figures/fig2_decomposition.py` | outcome labels lower-cased: "private gp choice" (Malmö) | the label as the spec gives it, in parentheses, after a colon or as a sentence of its own after the title |
| Same | every generator of a period plural (full report, sheet, Tables A and B, Figure 1, the H5 label of `hub/sensitivity.py`) | the label with an s ("censuss" for census) | `period.plural`, optional, default the label with an s (V7 of `hub/spec.py`), so that no output of an earlier spec changes. Spec template, request template and README updated |
| Same | `hub/build_strata.py`, data report | `str.capitalize()` on the area label ("Eu country-periods"), the fixed word "individuals" for the unit ("Individuals (denominator)" for contacts) | the first letter raised and the rest as the spec gives it, the unit of the spec (B12) |
| A list (found on the way) | `hub/tables.py`, note of Table 1 | "by sex and age group and education" | "by sex, age group and education" |
| A list (found while reading the rendered sentences) | `hub/report_sheet.py` and `hub/report_full.py`, wherever the area and the dimensions are named together | with one dimension "how strongly area, group structure", "the combinations of area, income" | "area and group", "area and income"; with two or more dimensions unchanged |

Left as they are, with the reason:
- A category without `text` gets its label in lower case as its words in running text (`hub/keys.py`, `stratum_texts()`).
  It is the default for a missing field, and every spec of the tests states the text. Requiring the text is a decision
  for a later version.
- "individuals" as the engine's term in the rule of minn: the analysis log ("kept in those that count individuals"), the
  stop message B11 of `hub/build_strata.py` and the definitions of `KEYS.md`. They state the rule of the engine (note of
  v1.6.2), not a count of the spec's units, and `KEYS.md` is unchanged.
- The compounds "{area}-{period}" and "stratum-{periods}" of the VT design. They join two nouns of the spec and assume no
  property of either.
- The words inside the figure images (axis labels, legends, the boxes of Figure 1) were read in the code, not by a test
  (`tests/run_tests.py`, "Not tested").

### The test (c)

`hub/check_report.check_wording()` (C18) fails on: an article ("a", "an") directly before a word of the spec; the four
patterns of the review ("risk of a", "in (a) {dimension} pattern", "{units} without", the verbs arose, occurred, lived and
happened); "{units} with {case words}" and "{units} were {case words}"; a preposition or a verb directly before the words
of a stratum; a plural formed with an s where the spec gives another, and "every {plural}"; an outcome label lower-cased
where it holds a capital after its first letter. It is a function for the tests and is not run on an analysis, since a
word of a spec may coincide with a fixed word of the text.

`tests/wording/test_wording.py` (fast): four bases (the second-structure long table at level publication and microdata,
the golden Malmö case, the hand-computed case of minn) run once each; the full report, the report sheet and the data
report are then rendered from their locked results with the words of every spec of the tests (golden VT, golden Malmö,
second_long, second_microdata, the specs of the known structure, the S8 toy, the stress case, minn) and of two more sets:
VOWEL (inpatient stays, outpatient visits, islands, hours, income, education) and PERSON (children, unemployed people,
European countries, censuses, an outcome label "GP visit"). The texts that the user writes in a spec are replaced by
neutral ones. 45 of 45 checks, 128 texts, 0 findings. The same test against the generators of `65c3feb` (the new check
function added): 5 of 45 checks, 1,289 findings, the four sentences of the review among them.

`tests/planted_errors/test_planted_errors.py` (P8): the four sentences of the review planted in the full report and the
report sheet of the golden VT case, each found, and the clean full report and report sheet as controls (the texts of
the spec written through keys set aside). The planted typed number of the sheet follows the new wording of Question 1.
44 checks: 31 planted errors caught, the swapped numbers warned, 12 clean controls passed.

Commits: `d7fd312` (the fix, the check and the tests), `14b6505` (the lists with "and"). No key and no golden value
changes.

### The final run

Tested commit `14b6505` (the last change to the toolkit; `MANIFEST.sha256` regenerated and checked, 145 files). All
tests with the ESS stratum table supplied, working tree clean (`tests/run_tests.sh all`, 23 minutes): **18 passed,
0 failed, 0 skipped of 18**. Fast: `unit/test_keys` 38 of 38, `unit/test_scope` 19 of 19, `golden_malmo/test_malmo` 16
of 16, `synthetic/test_synthetic` 32 of 32, `minn/test_minn` 24 of 24, `s8_toy/test_toy` 47 of 47, `wording/test_wording`
45 of 45 (128 texts, 0 findings), `planted_errors/test_planted_errors` 44 of 44 (31 planted errors caught, the swapped
numbers warned, 12 clean controls passed). Golden: `golden_vt/test_build` 47 of 47, `golden_vt/test_engine` 31 of 31,
`golden_vt/test_sensitivity` 21 of 21, `golden_vt/test_results` 32 of 32 (644 glmer values, 0 differ from VT),
`readme_run/test_readme` 5 of 5, `stress/test_stress` 6 of 6 (334 and 340 labels of the sheet inside their column and the
page), `engine_version/diff_results` 0 changes, `golden_ess/test_programs` 5 of 5 outputs, `golden_ess/test_derived` 115
of 115, `golden_ess/test_weighted` 9 of 9. No golden value changed. GitHub Actions: the fast job passed on `d7fd312`
(runs 45006960373, push, and 45006965404, pull request) and on `14b6505` (45007175141 and 45007179443).

`TEST_REPORT.md` from `14b6505` and the test lines of `docs/design/release_notes_v1.0.0.md` are committed in the records
commit that follows `14b6505`. It differs from `14b6505` only in `TEST_REPORT.md`, the release notes and this log, and it
is the target commit of the release: `a2dee0f` (`a2dee0f0d6889485ead28d5e9df6c6f720739d11`).

GitHub Actions on `a2dee0f`: run 45009150702 (golden dispatched by Claude, decision d), fast passed and golden passed:
15 passed, 0 failed, 3 skipped (the golden ESS tests, without the ESS stratum table), among them `wording/test_wording`
45 of 45 and `planted_errors/test_planted_errors` 44 of 44 (stress test 866 s on the runner); `golden_vt/test_results`
32 of 32 with 598 of the 644 glmer values differing from VT on the runner, the largest relative difference 3.2e-6
(`tr.re.area.absdiff_max`), 0 beyond 1e-5 and 0 changed at the printed precision, as in every earlier golden run
(decision 4 of the step 4 STOP). The counts are read from the log of the job. The push and the pull request of
`a2dee0f` also passed the fast job (runs 45009145814 and 45009151184).

`docs/design/release_checklist.md` is filled in with the target commit `a2dee0f`, the SHA-256 of the attachments and the
notes, and the steps for Johan, in the commit that follows `a2dee0f` (the head of `build/v1.0.0`), which differs from it
only in the checklist and this log.

## Next step as of 2026-11-22, after the golden run on a2dee0f (build chat 7), superseded

State (2026-11-22, build chat 7): Johan's decision on `65c3feb` is built (section "Build chat 7" above), all tests pass
from `14b6505` (18 of 18 with the ESS table), the fast and golden jobs passed on the target commit `a2dee0f` (run
45009150702), and `docs/design/release_checklist.md` is filled in with that target. `docs/design/project_instructions.md`
is unchanged.

1. **Johan** reads the report of build chat 7 and, if he approves, performs in the GitHub web interface, following
   `docs/design/release_checklist.md`: the merge of pull request #1 (`build/v1.0.0` into `main`) with a merge commit,
   and the release `v1.0.0` on the target commit named there (`a2dee0f`, not `d32bac6`). If he does not approve, a
   build chat makes the changes on `build/v1.0.0`, reruns every test and fills in the checklist again with the new
   target commit.
2. **A new build chat** then takes over step 5:
   1. **Checks** and records in this log: the tag `v1.0.0` points to the target commit of the checklist; `main`
      contains the target commit and every tagged commit of both repositories (`git merge-base --is-ancestor`); the
      submodule `engine/` on `main` pins `1ec2dc4`; the notes of the release equal `docs/design/release_notes_v1.0.0.md`
      at the target commit and hold no "TO FILL"; the attachments `MANIFEST.sha256`, `KEYS.md` and `TEST_REPORT.md`
      equal those files at the target commit; the golden job of GitHub Actions ran on the tag and passed;
      `smaihda-hub` is private (no Zenodo archive until it is public).
   2. **Writes the project documents of step 5.2** in the hub project: `claude/00_START_HERE.md`,
      `claude/HUB_rules.md`, `claude/HUB_changelog.md` (hub tag and commit, engine tag and commit, default settings,
      the test results one line each, the untested paths), `claude/HUB_registry.md` (header row only) and
      `claude/HUB_request_template.md` (the request template of the release, with its questions of the scope). Johan
      pastes `docs/design/project_instructions.md` of the release into the project instructions.
   3. **Commits the step 5 record of this log** on a new branch from `main` (the tag stays on the release commit),
      through a pull request that Johan merges.
   4. **Reminds Johan** to remove the build inputs from the project files of the hub project, the VT package in
      particular, since it holds the locked results of an unpublished study. The ESS stratum table stays (the golden
      ESS tests need it, and it is never committed).
3. Requests for later versions, decided when the data of the ST project show what is needed: P1 and P3 to P6 (layout
   for many areas and strata, section of the step 4 STOP), P8 (benchmark and strategy, v1.1.0, section of build chat
   6), and from build chat 7 whether a category must state its text in running text (now its label in lower case by
   default).

## 2026-11-22. Build chat 7 (continued): Johan's review of f447220; the text of the sheet inside its columns, no hyphen that joins a word of more than one word

Johan reviewed `f447220` (tested `14b6505`, proposed target `a2dee0f`) (USER). Confirmed: `d7fd312` and `14b6505` as
described, `a2dee0f` and `f447220` changing only records; `hub.manifest --check` at `a2dee0f`, 145 files and 0 problems;
engine `1ec2dc4`; the SHA-256 of `MANIFEST.sha256`, `KEYS.md` and `TEST_REPORT.md` equal to the attachments; release notes
without "TO FILL"; `project_instructions.md` unchanged; golden run 45009150702 on `a2dee0f` passed; a full rerun in his
review session on `a2dee0f`, 15 passed and 3 skipped (ESS), glmer values identical to VT. The reworded sentences, read side
by side for Malmö, the synthetic specs, the S8 toy and minn, are correct for case words naming an event and a person.

Decisions (USER, Johan, 2026-11-22): V7 (`period.plural`) is accepted. Two defects of the report sheet are fixed before
the release:
1. Layout. The words of a stratum were a no-wrap span (class `nw`), followed by ")" and the punctuation. On page 2 of the
   golden Malmö sheet, "(women aged 55–64 with low income)." in Q1 and Q2 of psychotropic medication ran about 5 px
   beyond its column into the gutter (Playwright at A4 width), and a longer stratum text in a sheet with two or three
   outcomes would overlap the next column. `check_sheet_layout()` measured the labels of the figures, not the text of
   the question table. Asked: a rule that keeps every line inside its column, the check extended to every text line of
   the sheet for every test spec, a planted error.
2. Wording. `self.dimc` joined the dimension labels with hyphens, so that a label of more than one word gave
   "sex-age group-income" (Malmö, second_long, second_microdata) in the heading and answer of Q2, the headings of Q3 and
   Q5 and the caption of page 1. Asked: the form of Q4 (or the compound only where every label is a single word), a
   finding of `check_wording()` for a hyphen that joins a label of more than one word, a planted error.

### What was built

| | Was | Now |
|---|---|---|
| Words of a stratum on the sheet | a no-wrap span (`nw`) | they wrap as the rest of the text (class `st`), a range of numbers (55–64) kept whole (class `nb`). An inline block that wraps only when the whole stratum does not fit the column was tried on the Malmö sheet and left short lines ("from 13.6%" alone on its line) |
| `check_sheet_layout()` (P3) | the labels of the figures, the headings and notes by their box | also every word of the text outside the figures (headings, question table, notes, footer), measured by its line box against the content box of its column (a cell of a table, else the nearest block, without its padding) and the page. The line of the checks reads "n labels and m lines of text inside their column and the page, k outside" |
| When the layout is checked | with the PDF only | on every run where Chromium for Playwright is installed, required with the PDF (`run_analysis.py`), so on the run of every test spec. Without the browser and without the PDF it is reported as not checked (README) |
| Q2 of the sheet | "Is the sex-age group-income pattern the same in every area?", "the sex-age group-income difference in the area departed from the shared sex-age group-income difference" | "Is the pattern of sex, age group and income the same in every area?", "the difference by sex, age group and income in the area departed from the shared difference" |
| Q3, Q5, caption of page 1 | "the sex-age group-income strata", "in each sex-age group-income stratum" | "the strata of sex, age group and income", "in each stratum of sex, age group and income" |
| The combination of the area and the period, and of a stratum and the period (full report, Tables A and SI-3, sheet, Figure 1, the H5 label, data report) | "{area}-{periods}" for any label: "European country-censuses" | `hub/spec.py` `combination()` (V8): "region-months" where both words are single words, "combinations of European country and census" otherwise |
| "{area}-sociodemographic (A-SD) strata" (full report, Table 2, the do-file comment) | "European country-sociodemographic" | `asd_words()` (V8): the generic term of the ESS preprint, "area-sociodemographic", where the area label has more than one word |

The form of Q4 was chosen for the dimensions rather than the compound for single words: one form for every spec, with
no rule that depends on the words. The area-period compound is kept for single words, since "region-month" is the
term of VT throughout the reports and the H5 label of the locked results, and every spec of the tests has single
words; no output of a test spec changes by V8. The section "Build chat 7" above said that the compounds "{area}-{period}"
"assume no property of either" word; that was wrong for a label of more than one word, and V8 corrects it.

`check_wording()` (C18) finds a hyphen that joins a word of the spec of more than one word to another word (HYPHEN), for
every word of the spec (dimension, area, period, unit, case words). The VOWEL set of the wording test has a period of
two words (academic year), the PERSON set an area of two words (European country).

Tests: `tests/wording/test_wording.py` checks the layout of its 40 rendered sheets (4 bases x 10 word sets) and holds the
HYPHEN planted error with its clean control on the sheet of the long table of the second structure with its own words
("Is the sex-age group-education pattern the same in every area?" found, "Is the pattern of sex, age group and education
the same in every area?" passes): 48 of 48. `tests/planted_errors/test_planted_errors.py` (P9): a stratum that cannot wrap,
longer than its column, planted in Q1 of the golden VT sheet, found ("TEXT OUTSIDE page 2 td"), with the clean sheet as
control: 46 checks, 32 planted errors caught, the swapped numbers warned, 13 clean controls passed. The same wording test
against the generators of `f447220` (the new check functions appended): 23 of 48 checks, 255 findings, among them the
compounds of the dimensions on the sheets of Malmö, second_long and second_microdata, the area-period compounds of the
VOWEL and PERSON sets, and words outside their column on 13 of the 40 sheets: ").", 5.5 px into the gutter, on every sheet
of the Malmö base (the case of the review), and, with the longer dimension words of the VOWEL and PERSON sets, the no-wrap
compound of the dimensions in the question column and the answers, up to 75.3 px beyond it ("household type-occupation"),
a second form of the defect of item 1 that the new check finds. Malmö now: 137 labels and 148 lines of text inside their
column and the page.

Found while reading the page 2 preview of the long table of the second structure, and fixed in `4bb97bb`: a count of
one took the plural. The sheet wrote "1 area-quarters were not reported" (footer); it now writes "1 area-quarter was not
reported", "1 individual (0.01%) was masked" and "has 1 stratum without reported ..." (S14). A search of the outputs of the
full run for "1" followed by a plural found two more in the full report: "raised the level of 1 areas" (Question 1, the
known-equal synthetic spec), now "1 area", and "The tables of the analysis are those of the specification (1 tables)"
(checks, every spec with one period), now "The table of the analysis is that of the specification (1 table)" (F12).

Commits: `bc6431d` (the layout, the hyphen, V8, the tests) and `4bb97bb` (a count of one). A full run from `bc6431d` passed
18 of 18; its `TEST_REPORT.md` was committed with `4bb97bb` by mistake and is replaced by the one from `4bb97bb` below.
`docs/design/project_instructions.md` is not changed by the fix.

### The final run

Tested commit `4bb97bb` (the last change to the toolkit; `MANIFEST.sha256` regenerated and checked, 145 files). All
tests with the ESS stratum table supplied, working tree clean (`tests/run_tests.sh all`, 22 minutes): **18 passed,
0 failed, 0 skipped of 18**. Fast: `unit/test_keys` 38 of 38, `unit/test_scope` 19 of 19, `golden_malmo/test_malmo` 16
of 16, `synthetic/test_synthetic` 32 of 32, `minn/test_minn` 24 of 24, `s8_toy/test_toy` 47 of 47, `wording/test_wording`
48 of 48 (128 texts, 0 findings, 40 sheets with 0 lines outside their column), `planted_errors/test_planted_errors` 46 of
46 (32 planted errors caught, the swapped numbers warned, 13 clean controls passed). Golden: `golden_vt/test_build` 47 of
47, `golden_vt/test_engine` 31 of 31, `golden_vt/test_sensitivity` 21 of 21, `golden_vt/test_results` 32 of 32 (644 glmer
values, 0 differ from VT), `readme_run/test_readme` 5 of 5, `stress/test_stress` 6 of 6, `engine_version/diff_results` 0
changes, `golden_ess/test_programs` 5 of 5 outputs, `golden_ess/test_derived` 115 of 115, `golden_ess/test_weighted` 9 of 9.
No golden value changed.

The layout of the report sheet, every label and every line of text inside its column and the page, in the run of every
test spec: golden VT 127 labels and 147 lines, golden Malmö 137 and 148, second_long 62 and 95, second_microdata 59 and
94, the known structure 55 to 56 and 86 to 87, the S8 toy 47 and 83, minn 49 and 82, stress 334 and 252 (strata from 8:
340 and 252), the benchmark case of the planted errors 48 and 84; 0 outside in each.

`TEST_REPORT.md` from `4bb97bb` and the test lines of `docs/design/release_notes_v1.0.0.md` are committed in the records
commit that follows `4bb97bb`, which differs from it only in those two files and this log and is the target commit of
the release: `6cfd49a` (`6cfd49a94213aa74c57c5f545bc82d45a9098404`).

GitHub Actions on `6cfd49a`: run 45023374272 (golden dispatched by Claude, decision d), fast passed and golden passed:
15 passed, 0 failed, 3 skipped (the golden ESS tests, without the ESS stratum table), among them `wording/test_wording`
48 of 48 and `planted_errors/test_planted_errors` 46 of 46; `golden_vt/test_results` 32 of 32 with 598 of the 644 glmer
values differing from VT on the runner, the largest relative difference 3.2e-6 (`tr.re.area.absdiff_max`), 0 beyond 1e-5
and 0 changed at the printed precision, as in every earlier golden run. The counts are read from the log of the job. The
push and the pull request of `6cfd49a` also passed (runs 45023367461 and 45023372919), and so did the fast job on `bc6431d`
and `4bb97bb`.

`docs/design/release_checklist.md` is filled in with the target commit `6cfd49a`, the SHA-256 of the attachments and the
notes, and the steps for Johan, in the commit that follows `6cfd49a` (the head of `build/v1.0.0`), which differs from it
only in the checklist and this log.

## Next step as of 2026-11-22, after the golden run on 6cfd49a (build chat 7), superseded

State (2026-11-22, build chat 7): Johan's decisions on `65c3feb` and `f447220` are built (sections "Build chat 7" and
"Build chat 7 (continued)" above), all tests pass from `4bb97bb` (18 of 18 with the ESS table), the fast and golden jobs
passed on the target commit `6cfd49a` (run 45023374272), and `docs/design/release_checklist.md` is filled in with that
target. `docs/design/project_instructions.md` is unchanged.

1. **Johan** reads the report of build chat 7 and, if he approves, performs in the GitHub web interface, following
   `docs/design/release_checklist.md`: the merge of pull request #1 (`build/v1.0.0` into `main`) with a merge commit,
   and the release `v1.0.0` on the target commit named there (`6cfd49a`, not `d32bac6` or `a2dee0f`). If he does not
   approve, a build chat makes the changes on `build/v1.0.0`, reruns every test and fills in the checklist again with
   the new target commit.
2. **A new build chat** then takes over step 5:
   1. **Checks** and records in this log: the tag `v1.0.0` points to the target commit of the checklist; `main`
      contains the target commit and every tagged commit of both repositories (`git merge-base --is-ancestor`); the
      submodule `engine/` on `main` pins `1ec2dc4`; the notes of the release equal `docs/design/release_notes_v1.0.0.md`
      at the target commit and hold no "TO FILL"; the attachments `MANIFEST.sha256`, `KEYS.md` and `TEST_REPORT.md`
      equal those files at the target commit; the golden job of GitHub Actions ran on the tag and passed;
      `smaihda-hub` is private (no Zenodo archive until it is public).
   2. **Writes the project documents of step 5.2** in the hub project: `claude/00_START_HERE.md`,
      `claude/HUB_rules.md`, `claude/HUB_changelog.md` (hub tag and commit, engine tag and commit, default settings,
      the test results one line each, the untested paths), `claude/HUB_registry.md` (header row only) and
      `claude/HUB_request_template.md` (the request template of the release, with its questions of the scope and the
      period in words, singular and plural). Johan pastes `docs/design/project_instructions.md` of the release into
      the project instructions.
   3. **Commits the step 5 record of this log** on a new branch from `main` (the tag stays on the release commit),
      through a pull request that Johan merges.
   4. **Reminds Johan** to remove the build inputs from the project files of the hub project, the VT package in
      particular, since it holds the locked results of an unpublished study. The ESS stratum table stays (the golden
      ESS tests need it, and it is never committed).
3. Requests for later versions, decided when the data of the ST project show what is needed: P1 and P3 to P6 (layout
   for many areas and strata, section of the step 4 STOP; the stress sheet still runs to five pages), P8 (benchmark and
   strategy, v1.1.0, section of build chat 6), and from build chat 7 whether a category must state its text in running
   text (now its label in lower case by default).

## 2026-11-22. Build chat 8: step 5, the release checked and the project documents

Johan reported (USER, 2026-11-22): pull request #1 merged with a merge commit (`cce9a28`); release `v1.0.0` published on
`6cfd49a94213aa74c57c5f545bc82d45a9098404` with the notes of `docs/design/release_notes_v1.0.0.md` and the three
attachments; the golden job on the tag is run 45054548799; `docs/design/project_instructions.md` of the release
(SHA-256 `299e90c4…`) pasted into the project instructions; V8 (`combination()`) accepted.

### The checks of step 5.1

Made in this chat with the GitHub API, a clone of `main` and a fresh clone of the tag with its submodule.

| Check | Result |
|---|---|
| The tag `v1.0.0` points to the target commit of the checklist | Pass: a lightweight tag on `6cfd49a94213aa74c57c5f545bc82d45a9098404`. Release "smaihda-hub v1.0.0", published 2026-11-22 18:20 UTC by Johan, latest, not a draft, not a pre-release |
| `main` holds the merge | Pass: `main` is `cce9a28a326a783da5afce94d975148f32b533f0`, a merge commit with the parents `08cf6a9` (the earlier `main`) and `78d31bd` (the head of `build/v1.0.0`); pull request #1 merged by Johan at 18:16 UTC. The tree of `main` equals that of `78d31bd` |
| `main` contains the target commit and every tagged commit (`git merge-base --is-ancestor`) | Pass: `6cfd49a`, `4bb97bb` and `78d31bd` in `main` of `smaihda-hub`; `6daa022` (`v1.9.0`) and `1ec2dc4` (`v1.10.0`) in `main` of `smaihda` (`7f9f73a`), each tag on its commit of the checklist |
| The submodule `engine/` pins `1ec2dc4` | Pass: on `main` and at the tag, `1ec2dc474f74bae9e6f8060f2b075ee85328a6a8`; the fresh clone of the tag checked it out from the public `smaihda` without a credential |
| The notes equal `docs/design/release_notes_v1.0.0.md` at the target commit and hold no "TO FILL" | Pass: equal after normalising the line endings (the web form stores the body with CRLF, 4,767 bytes against 4,744); "TO FILL" absent from both |
| The attachments equal the files at the target commit | Pass, byte for byte: `MANIFEST.sha256` `442432d2…`, `KEYS.md` `16d580f3…`, `TEST_REPORT.md` `83eb6838…`, as in the checklist |
| The golden job ran on the tag and passed | Pass: run 45054548799 (event push, ref `v1.0.0`, `6cfd49a`), job golden success in 20 minutes, the fast job skipped on a tag by the workflow. 15 passed, 0 failed, 3 skipped (the golden ESS tests, without the ESS stratum table); `golden_vt/test_results` 32 of 32 with 598 of the 644 glmer values differing from VT, the largest relative difference 3.2e-6 (`tr.re.area.absdiff_max`), 0 beyond 1e-5 and 0 at the printed precision, as in the earlier golden runs. The push of `main` (run 45054120210) also passed |
| `smaihda-hub` is private | Pass: private (GitHub API), no Zenodo archive |
| The fresh clone of the tag as an analysis chat makes it | Pass: `git clone --branch v1.0.0 --depth 1 --recurse-submodules --shallow-submodules`, the hub at `6cfd49a`, `engine/` at `1ec2dc4`, `VERSION` 1.0.0, `python -m hub.manifest --check` 145 files and 0 problems |

The branch `build/v1.0.0` is kept until Johan deletes it; its head `78d31bd` is in `main`.

### The project documents of step 5.2

Written in the hub project (Projects tool) on 2026-11-22. The SHA-256 of each equals the version the project returned.

| Document | SHA-256 | Content and sources |
|---|---|---|
| `claude/00_START_HERE.md` | `8bca7be7…` | Reading order, the role of each project document and project file, the two repositories, how an analysis chat clones and checks the release in force (the commands of the check above), the commands of an analysis |
| `claude/HUB_rules.md` | `9d985f96…` | §1 to §4 of `VT_writing_rules.md` (revision 3), generalised to the words of the spec and matched to what `hub/check_report.py` of the release fails and warns: the allow-list (95, 1.96, 50, 100 and the design constants), the fixed phrases, the number words, the formats of the keys, the terms with the area label, V8 (`combination()`, `asd_words()`), the count of one, the content rules, the style. A table at the end lists what was left out and why (the waiting-time study, the manuscript, BMC, the workflow in Claude Docs) |
| `claude/HUB_changelog.md` | `1e562688…` | v1.0.0 in force: hub tag and commit, engine tag, commit and DOIs, the SHA-256 of the manifest, `KEYS.md`, `TEST_REPORT.md`, the project instructions and the request template, the tested environment, the defaults of `hub/spec.py` (`DEFAULT_SETTINGS`, `DEFAULT_MASKING` and the defaults of the words), the 18 tests one line each with the tag run, the untested paths of the README and the release notes, and the known defects (requests 1 and 2 below) |
| `claude/HUB_registry.md` | `5e8912dc…` | The header row only: ID, date, source, extract date, licence, SHA-256 of data and spec, hub and engine tags, level, status |
| `claude/HUB_request_template.md` | `6d03809b…` | `templates/request_template.md` of the release, unchanged (the same SHA-256). Not `docs/design/request_template.md`, the design draft of step 1 (request 4) |

### Requests for later versions

Patch release v1.0.x: wording, records and labels, no golden value changes.

1. **Cross-section wording** (USER, Johan, 2026-11-22). With a single period, leave out the sentences on area-periods.
   The Malmö sheet (one period, labelled "table") writes "0 area-tables were not reported" in the footer of page 2
   (`hub/report_sheet.py`, `missing()`, lines 617–627 at `6cfd49a`), whose first sentence also names "area-tables not
   reported". The same holds for every generated text that writes such a sentence with one period.
2. **Count of one** (USER, Johan, 2026-11-22). The search of build chat 7 covered the outputs of the tests, not every
   construction of the generators. `hub/report_full.py` (lines 234–235 at `6cfd49a`, the masked strata of the data
   section) and `hub/tables.py` (lines 400–401, the note of the table) would still write "1 stratum-months in 1
   region-months, 1 individuals". Add a check that renders the texts with every count set to 1.
3. **The label "P3"** (USER, Johan, 2026-11-22). The check of the layout of the text of the report sheet is labelled
   "P3" in `hub/check_report.py` (lines 79, 557 and 603 at `6cfd49a`), `run_analysis.py` (line 242),
   `tests/golden_malmo/test_malmo.py` (line 90), `tests/planted_errors/test_planted_errors.py` (line 24) and this log
   (section "Build chat 7 (continued)", "What was built"). This clashes with request P3 of the scope table (one sheet per
   group of areas, not built). Rename it, for example "P2, text", so that P3 is not read as built. Found while listing
   these: "P3." also numbers an adaptation in the header lists of `hub/check_report.py` (line 361) and
   `tests/planted_errors/test_planted_errors.py` (line 7), a third use of the label that the rename can cover.
4. **Records of the tag written before the release** (found in step 5, for Johan to decide). The README says "Status:
   version 1.0.0 in preparation, private", `CHANGELOG.md` heads its section "v1.0.0 (not yet released)", and
   `docs/design/request_template.md` is the design draft of step 1, which differs from `templates/request_template.md`,
   the template of the release (it has no questions of the scope and no benchmark, and offers Swedish for the report sheet). `docs/design/project_instructions.md`,
   pasted into the project, still says "Until v1.0.0 is released, every chat is a build chat, and the documents in the
   reading order below do not exist yet." The README, the changelog and the project instructions are in
   `MANIFEST.sha256`, so a change to them on `main` alone would make `main` fail the manifest check: the fix belongs to
   the v1.0.1 release (the status and the date of v1.0.0, the sentence of the project instructions, the design draft
   removed or marked as superseded). Johan may change the sentence in the project instructions of the project at once.

Minor versions or later, decided when the data of the ST project show what is needed (unchanged): P1 and P3 to P6
(layout for many areas and strata, section of the step 4 STOP), P8 (benchmark and strategy, v1.1.0, section of build
chat 6), whether a category must state its text in running text (build chat 7), and the requests named in the
questions of the scope of `templates/request_template.md` (reports in Swedish, neutral wording of a direction that is
not a judgement, a strategy worded from the benchmark, other presentations of many areas).

### Step 5.3 and 5.4

This record is committed on the branch `build/v1.0.0-step5`, made from `main` at `cce9a28`, and goes to `main` through
a pull request that Johan merges. The tag stays on `6cfd49a`. The build log is one of the records that
`MANIFEST.sha256` leaves out (`hub/manifest.py`), so the change keeps `main` valid against the manifest.

Johan is reminded to remove the build inputs from the project files of the hub project: the VT package v1.9.1 in
particular, since it holds the locked results of an unpublished study, and the VT tools and ESS v1.39, which the
release has replaced. The ESS stratum table stays (the golden ESS tests need it, and it is never committed), as do the
two preprints with their supplements and Merlo, Wagner and Leckie (2019), which `claude/00_START_HERE.md` lists as
sources of the method.

## Next step

State (2026-11-22, build chat 8): v1.0.0 is released and checked (section "Build chat 8" above), the five project
documents of step 5.2 are in the hub project, and the project instructions are those of the release. The build of
v1.0.0 is complete once this record is in `main`.

1. **Johan** merges the pull request of `build/v1.0.0-step5` into `main` with a merge commit, removes the build inputs
   from the project files (step 5.4 above), and may delete the branches `build/v1.0.0` and `build/v1.0.0-step5`.
2. **Analysis chats** can start with the release in force: `claude/00_START_HERE.md`, then a filled copy of
   `claude/HUB_request_template.md` and the data. The first planned is the ST project (waiting times in primary care).
3. **A build chat for v1.0.1**, when Johan decides (before the first analysis or after its first gaps): requests 1 to 3
   above, and 4 if Johan accepts it, on a new branch `build/v1.0.1` from `main`; every test rerun with the ESS table and
   the golden job on the target commit; a release checklist and release notes for v1.0.1; after Johan's release, the
   checks of step 5.1 and a new first section of `claude/HUB_changelog.md` (the known defects that are fixed moved out).
