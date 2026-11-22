# Step 1. Inventory and mapping

Build chat 2, 2026-11-20, on `build/v1.0.0`. Build prompt version 2 (`docs/design/build_prompt.md`, identical to the prompt pasted in the chat). The file-by-file proposal is in `step1_inventory.csv` (237 files, the VT tools included: package, path, size, SHA-256, proposal, target, reason). This document summarises it and lists the decisions that wait for Johan.

## 1. Environment and repositories (step 0)

| Item | Result |
|---|---|
| System | Ubuntu 24.04.5 LTS |
| Python and packages | Python 3.13.18, numpy 2.5.3, scipy 1.18.1, pandas 3.0.5, matplotlib 3.11.2, openpyxl 3.1.5, PyYAML 6.0.3, python-docx 1.2.0 |
| R | R 4.3.3 and lme4 1.1.35.1, installed with `apt-get install -y r-base-core r-cran-lme4`. The same versions as the VT locked file |
| Stata | Not available (expected). Stata checks stay with the Stata kit |
| `smaihda` | Private. `build/v1.0.0` checked out: `LICENSE` (CC BY 4.0) only. `main` holds no files |
| `smaihda-hub` | Private. `build/v1.0.0` checked out: `LICENSE`, `LICENSE-docs`, `README.md`, `docs/build_log.md`, `docs/design/` |
| Licence files | Unchanged. SHA-256: `smaihda/LICENSE` d557539d…, `smaihda-hub/LICENSE` d1657846…, `smaihda-hub/LICENSE-docs` 5086e065… |

## 2. Inputs (step 1.1)

| Input | Where it came from | SHA-256 |
|---|---|---|
| `VT_SMAIHDA_package_v1.9.1_for_hub.zip` | Project file | `30c3d9f5ae812707593ab9112c85dce0cd9ce61b241f988cc6dd8bf4fdeee736` |
| `SMAIHDA Manuscript and files including Python and R scripts.zip` (S-MAIHDA preprint v2 and its 16 supplementary files) | Project file | `b257c94ebcfe6a4c6acd42e6cbe0c86474344f545284e08e6e3e0f630504708c` |
| `ESS Manuscript and files.zip` (ESS preprint v2 and its 7 supplementary files) | Project file | `696b1c15288f5258e6ab9f095657e35c41a34dfa007fea07502fc0afa849b80c` |
| `ESS_tabla_estratos_n_casos.csv` | Project file, never committed | `e55ee0abd45db660ced8b46f1144689a78d73343af79026159b4c9c29cffd3e2` |
| Build prompt v2 | Attached to the chat; identical to `docs/design/build_prompt.md` apart from the final newline | `262af01064c2419ec27dcdf90e6e5fdcb2ae79473e5d733231b677ed4bf2b035` |
| `VT_tools_for_hub_build_2026-11-20.zip` | Project file, added after the STOP (section 11) | `6f6286c6508da861f39ab4b4611ac2453762e45cd3ea15381fb6fec1207f933b` |
| ESS v1.39 (`Article_ESS_S-MAIHDA_v1.39.pdf`) | Project file, added after the STOP (section 11) | `e9a72db6ecd2a1ab23cccba43cb2f9c87186ced70b0da62e60643db15f60d33c` |

The S-MAIHDA preprint is version 2, posted 16 October 2026, CC BY 4.0. The ESS preprint is version 2, posted 30 October 2026, CC BY 4.0. Archives were unpacked byte for byte, nested archives included. The project file `Merlo 2019_obesity.pdf` is not an input of the build.

Supplementary files identified by their content:
- S-MAIHDA: S1 Text (media-1), S1 File Stata package v1.9.0 (media-2), S2 Text tables (media-3), S2 File Python (media-4), S3 Text compare measures (media-5), S3 File R (media-6), S4 Text opioid reanalysis (media-7), S4 File opioid strata (media-8), S5 Text Python (media-9), S5 File Malmö stratum table (media-10), S6 Text R (media-11), S6 File figure programs (media-12), S7 Text simulation (media-13), S7 File simulation (media-14), S8 File toy spreadsheet (media-15), S1 Checklist (media-16).
- ESS: S1 Text ESS files (media-1, was SI-A), S2 Text formulas (media-2, was SI-B), S3 Text secondary outcomes (media-3, was SI-C), S4 Text random effects (media-4, was SI-D), S1 File programs SI-1 to SI-7 (media-5), S2 File toy spreadsheet (media-6), S1 Checklist (media-7). The section numbers B.1 to B.7 of the formulas are kept in S2 Text.

## 3. VT package against its manifest (step 1.2)

`MANIFEST.sha256`: 156 of 156 files match, and every file of the package except the manifest is listed in it. The 8 SHA-256 recorded in `results/VT_results_locked.json` (`meta.sha256`) match the files.

## 4. Engine copies (step 1.3)

| File | VT copy against S-MAIHDA supplement (v1.9.0) | VT copy against `meta.sha256` of the locked file |
|---|---|---|
| `S2_File_smaihda_python.py` | Byte-identical (raw and after normalising line endings) | Match |
| `S3_File_smaihda_R.R` | Byte-identical | Match |
| `smaihda.ado` | Byte-identical | Match |
| `smaihda.sthlp` | Byte-identical | Match |

No difference. `SI-4b_compare_re_R.R` of the VT package is byte-identical to the file of the ESS supplement. All engine files use LF line endings and carry no byte-order mark. The v1.9.0 package also has `smaihda.pkg` (author: Juan Merlo) and `smaihda_v1.9.0_test.do`, which v1.10.0 was published without.

v1.9.0 against v1.10.0, Python: the only change is the weighting option (`weights=`, the functions `weight_columns`, `per_cell_w`, `neff_lin`) and the version lines. The header states that without weights every number is the v1.9.0 number.

## 5. Mapping (step 1.2)

| Package | Copy | Generalise | Reference (test input) | Leave out | Files |
|---|---|---|---|---|---|
| VT package v1.9.1 | 2 | 37 | 5 | 113 | 157 |
| S-MAIHDA supplement | 7 | 0 | 3 | 23 | 33 |
| ESS supplement | 5 | 1 | 24 | 12 | 42 |

"Leave out" covers mainly generated outputs (figures, printed outputs, intermediate tables), which the hub regenerates, and the engine copies of the VT package, which the hub takes from the submodule.

### 5.1 Programs, VT component to hub module

| VT or ESS component | Hub module | Generalisation |
|---|---|---|
| `SI-7_build_stratum_tables_VT.py` | `hub/ingest.py`, `hub/build_strata.py`, `profiles/socialstyrelsen_sdb.yaml` | Wide-layout reader, label normalisation, symbols X and --, margins kept apart, complete case and acceptance tests become generic. Regions with codes, months, measure names, title and footer checks, checksums and the group flag move to the profile and the VT spec |
| `SI-2_smaihda_python_VT.py`, `SI-2_smaihda_python_ESS.py` | `hub/run_engine.py` | Loop over the outcomes of the spec, one stratum table per outcome, area label from the spec, estimates at full precision |
| `SI-2b_coAUC_EAR_VT.py` | `hub/run_engine.py` (check) | Kept as an independent check of the engine's coAUC*EAR |
| `SI-2c_derived_measures_VT.py` | `hub/derived.py` | Names and labels from the spec; terms of the ESS preprint |
| `SI-3a_masking_tables_VT.py`, `SI-3_sensitivity_VT.py` | `hub/sensitivity.py` | H2 to H6 from the margins named in the profile; versions of `sensitivity_extra` from the spec; patient-chosen version removed |
| `SI-3_weighted_sensitivity.py` (ESS) | `hub/sensitivity.py` | Weighted versions for microdata with a weight variable (engine option `weights`, v1.10.0) |
| `SI-4_run_R_VT.R`, `SI-4c_compare_python_R.py` | `hub/r_twin/` | Outcome loop from the spec, 8-decimal comparison unchanged |
| `SI-4b_compare_re_R.R` | `third_party/ess_si/SI-4_R/` (decision 4) | Copied unchanged |
| `SI-4b_run_RE_VT.R` | `hub/re_compare.R` | Runner of `compare_re()` per outcome, strata and areas as contexts |
| `SI-5_bootstrap_comparison_VT.py` | `hub/bootstrap_compare.py` | Outcome loop, area label from the spec |
| `SI-6_Figures/*_VT.py` | `hub/figures/` | Labels, colour group and example areas from the spec; Figure 1 from the data report |
| `SI-8a`, `SI-8b` (Figures X2, X4) | data report and `hub/figures/` | Monthly series and missing-data pattern; the league table (X1) is left out |
| `build_results_VT.py` | `hub/build_results.py` | Outcome alias of the spec in place of `fv` and `tr`; provenance with toolkit and engine tags and commits |
| `ms_keys.py`, `lib/vtfmt.py` | `hub/keys.py` | `{key|spec}` and `render()`; specs `sd`, `sdlab`, `age`, `mlist` generalised to stratum, stratum label and area-period list |
| `lib/check_numbers.py` | `hub/check_numbers.py` | Allow-list 95, 1.96, 50, 100 plus `design_constants` of the spec |
| `make_report_sheet_VT.py`, `check_report_sheet.py` | `hub/report_sheet.py`, `hub/check_report.py` | Layout kept; up to 3 outcome columns; Stockholm footnote and the manuscript figure export removed |
| `make_tables_VT.py` | `hub/tables.py` (new) | The tables in the layout of ESS Tables 1 to 6 for section 7 of the full report |
| `make_review_VT.py` | `hub/report_full.py` (model) | Order of the ESS article; text by rule |
| `make_SI-1_do_VT.py`, `VALIDATION_GUIDE_Stata.md`, `RPV_rebuild_check_reconstructed.do` | `hub/stata_kit.py`, `templates/stata_validation_guide.md` | Expected values from the locked file; the rebuild do-file modelled on the reconstructed one |
| `diff_versions_VT.py` | `tests/engine_version/diff_results.py` | Used for test 4 |
| `SI-2d_ESS_engine_check.py` | `tests/golden_ess/run_ess_programs.py` | Rewritten for the folders of the published ESS supplement; table from `SMAIHDA_ESS_TABLE` |
| `run_all.sh` | `run_analysis.py run` | The whole chain from the locked spec |

### 5.2 Changes to the target structure, and why

1. `hub/tables.py` is added: the full report needs the tables in the ESS layout (section 7), and `make_tables_VT.py` has no place in the target structure.
2. `third_party/` is added, with its own `LICENSES.md`, for material published by others under CC BY 4.0 and used unchanged: `SI-4b_compare_re_R.R`, the ESS programs and their published outputs for golden ESS test (a), the R output of S6 Text and `text_numbers_decomposition.py` for golden Malmö, and the S8 File toy spreadsheet. The licence boundary then stays simple: everything outside `engine/`, `data/` and `third_party/` is MIT code or CC BY 4.0 documentation (decision 4).
3. The golden VT reference (the locked file v1.9.1 and the printed SI-2 and SI-4 outputs) goes to `data/golden_vt/` rather than `tests/golden_vt/expected/`, so that it is listed with its licence in `data/LICENSES.md` (decision 5). `tests/golden_vt/` holds the spec and the test code.
4. `hub/r_twin/` holds the R runner and the comparison; `hub/re_compare.R` sources `compare_re()` from `third_party/`.

## 6. VT-specific logic (step 1.4)

| Item | Where in v1.9.1 | Proposal |
|---|---|---|
| 90-day cut-off | Outcome `over90` in SI-2, SI-2b, SI-2c, SI-3, SI-4, SI-5, SI-6, SI-7, SI-8, report sheet, tables, review, `make_SI-1_do_VT.py` | VT spec: outcome case "Antal med väntetid över 90 dagar", denominator "Totalt antal", direction in words. 90 becomes a design constant of the VT spec. The profile names the five measure columns of the export |
| Patient-chosen column and its sensitivity analysis | `chosen`, `pc_n`, `pc_cases` in SI-7, SI-3, Figures 1 and 2, `build_results_VT.py`, Table 1, crosswalk, review | Removed from the hub. The profile still reads the column; it enters an analysis only through `sensitivity_extra`. Out of scope for the golden test (withdrawn) |
| Record-system changes | Not in the v1.9.1 code | The generic anomaly rule of the data report. The VT golden config lists the confirmed region-months as expected flags (decision 9) |
| Child and adolescent psychiatry | Not in the v1.9.1 code. The nearest VT-specific item is the two empty Gävleborg 0-17 treatment strata, written as text in the tables and the review | The data report reports empty strata generically. Johan to say what logic is meant (decision 9) |
| Stockholm footnote | `make_report_sheet_VT.py` (note "stockholm"), `make_review_VT.py` | Removed |
| Region and month labels of the extract | `REGIONS` (names, county codes, letters), `NORRA`, Swedish months, sexes, age bands, aggregate labels, title and footer checks, `CHECKSUMS`, `EXPECTED_MONTHS` in SI-7; `NOMBRE`, `EDAD` in SI-6; `EXAMPLE_REGIONS` in `build_results_VT.py`; Swedish sort in `vtfmt.py` | Generic layout to `profiles/socialstyrelsen_sdb.yaml`; this dataset's regions, codes, checksums, months, group flag and example regions to `tests/golden_vt/spec.yaml` |
| Phase prefixes `fv` and `tr` | `build_results_VT.py`, `vtfmt.py`, `ms_keys.py`, report sheet, tables, crosswalk, review, SI-8, `make_SI-1_do_VT.py` | Replaced by the outcome alias of the spec. The VT spec uses the aliases `fv` and `tr`, so that the hub's keys for the golden case keep the VT names and the comparison is direct |
| Manuscript workflow | `manuscript/template/` (`ms_keys.py`, `references.ris`), the BMC figure export in `make_report_sheet_VT.py`. Claude Docs is not in v1.9.1 (removed with draft 1) | Left out. `ms_keys.py` is generalised into `hub/keys.py` |
| Other VT-only items found | League table of the published indicator (SI-8a, Figure X1), the inverted direction against the published indicator, the one-page simplified report (SI-8c), the VT-ESS crosswalk | Left out; the direction is stated in the spec |

## 7. Data files (step 1.5)

| File | Source | Licence | Proposal |
|---|---|---|---|
| `Statistikdatabasen_2026-09-17 14_01_28.xlsx` (SHA-256 bb8f7dca…) | Socialstyrelsen, statistical database, Väntetider till specialiserad vård, extract 2026-09-17 | CC0 | Committed to `data/socialstyrelsen/`, name and bytes unchanged |
| `dataset-smaihda_stratum_table.csv` (SHA-256 d43bc5b2…) | S5 File of the S-MAIHDA preprint | CC BY 4.0, attribution to Merlo et al. 2026 | Committed to `data/malmo/` |
| Synthetic data | Generated by hub code | MIT, with the code | Committed to `data/synthetic/` |
| `ESS_tabla_estratos_n_casos.csv` (SHA-256 e55ee0ab…) | Built from ESS rounds 7 to 11 with the SI-7 program | CC BY-NC-SA 4.0 (ESS) | Never committed. Read from `SMAIHDA_ESS_TABLE`. `.gitignore` excludes its name. Its SHA-256 is recorded in the golden ESS config so the test can confirm the table |
| Golden VT values: `VT_results_locked.json` v1.9.1, `SI-2_VT_output.txt`, `SI-2_VT_estimates.json`, `SI-4_VT_output.txt` | VT package v1.9.1 | Results of an unpublished study; licence for Johan to set (decision 5) | Committed to the private repository; public only when the VT study is submitted or posted |
| Published ESS outputs (SI-2, SI-3, SI-4, SI-4b, SI-5) and the ESS programs | ESS supplement S1 File | CC BY 4.0, attribution to Merlo, Öberg, Rodriguez-Lopez and Perez-Vicente 2026 | `third_party/ess_si/` (decision 4) |
| R output on the Malmö table (S6 Text), `text_numbers_decomposition.py` (S6 File), toy spreadsheet (S8 File) | S-MAIHDA supplement | CC BY 4.0 | `third_party/` (decisions 4 and 6) |

The S4 File (opioid strata) is left out: it has no area and no case counts.

## 8. Engine version (step 1.6), preliminary run

The formal test is step 3.4. Run now to inform the decision on the pin:

| Run | Result |
|---|---|
| VT main analysis, Python, v1.9.0 | `SI-2_VT_output.txt` and `SI-2_VT_estimates.json` identical to the VT package (206 values, intervals included) |
| VT main analysis, R, v1.9.0 | `SI-4_VT_output.txt` and the point estimates identical to the VT package (76 values) |
| VT main analysis, Python and R, v1.10.0 against v1.9.0 | Identical, intervals included. The only changed lines are the version lines (2 in Python, 4 in R) |
| Malmö table, R, v1.9.0 | Identical to the published output in S6 Text (76 lines) |
| Malmö table, Python and R, v1.10.0 against v1.9.0 | Identical apart from the version line |
| ESS table, ESS programs with v1.10.0: SI-2, SI-3 (weighted), SI-4, SI-4b, SI-5 | Identical to the published outputs, apart from line endings, a byte-order mark and the R and lme4 version line of SI-4b (published with R 4.6.1 and lme4 2.0.6, run here with R 4.3.3 and lme4 1.1.35.1) |

The condition for pinning v1.10.0 holds for the main analysis. H2 to H6 are compared in step 3.4. The supplied ESS table reproduces the published ESS output, so it is the table of the preprint. The weighting path of v1.10.0 reproduces SI-3 of the ESS preprint and can be tested wherever the ESS table is supplied (decision 7).

## 9. Further findings

1. **Terms.** The VT programs use the terms of ESS v1.23 ("region ARD", "common ARD", "modification of the ARD", "EU reference"). The ESS preprint uses "country ARD*", "shared stratum ARD component (δ)" and "stratum ARD modification component (γ)". The hub follows the preprint; keys keep their names, labels and report text change.
2. **Six questions.** The ESS preprint (Section 2.3.2) states the six questions, two per component: Q1 and Q2 the specific contextual effects, Q3 and Q4 the general contextual effects (Q4 with CCI, G and CMI), Q5 and Q6 discriminatory accuracy. The draft mapping of the build prompt is checked against Section 2.3.2 and the VT report sheet in step 2b.
3. **The anomaly rule as written flags many Julys.** On the VT extract, 50% and 200% of the area's own median, on the published regional totals, flag 35 region-months, among them the confirmed record-system changes (Södermanland September 2025 in both phases, Blekinge treatment February and March 2026) and 25 Julys (the summer low). Comparing instead the area's share of the national total of the same period with its median share flags 11 region-months, the confirmed ones included, 4 of them in July (decision 8).
4. **ESS v1.39** is missing, so its differences from the preprint could not be checked (decision 2).
5. **The VT tools** are missing; they are needed in step 2b for the rules and the planted-error tests (decision 2).
6. **`SI-2d`** was written for the ESS package v1.23, which has `SI-2b_coAUC_EAR_ESS.py`. The published ESS supplement has no SI-2b, since v1.10.0 computes coAUC*EAR itself.
7. **The number 30** (smallest stratum shown in the ESS figures and in the ranges of the text) is on the report-sheet allow-list of VT. In the hub it becomes a setting of the spec (default 30, ESS), written through a key.

## 10. Decisions put to Johan at the STOP (answered in section 12)

1. Approve the mapping (sections 5 to 7 and `step1_inventory.csv`).
2. Supply the VT tools zip and ESS v1.39, or say that the build goes on without them.
3. Engine repository: go for the tags `v1.9.0` and `v1.10.0`; the pin v1.10.0 (condition met, section 8); `CITATION.cff` authors; commit layout (proposal: each version commit holds the published files of that version plus `README.md` and `CITATION.cff` written for that version, and is tagged).
4. `third_party/` with its own `LICENSES.md` (CC BY 4.0, with attribution) for the material in section 5.2, item 2, and the README's licence statement extended to it.
5. Golden VT values in `data/golden_vt/`, and their licence.
6. Use of the S8 File toy spreadsheet as a hand-computed test and of `text_numbers_decomposition.py` as a check of `hub/derived.py` on the Malmö table.
7. The weighting path tested by golden ESS test (a) where the ESS table is supplied (it reproduces SI-3), not in GitHub Actions; SI-3b (individual records) left out of v1.0.0.
8. The anomaly rule: as written (own median), relative to the national total of the period, or both.
9. The phases of the Södermanland flag, and what "child and adolescent psychiatry" refers to.

## 11. Inputs received after the STOP

**VT tools.** Five files: `README.md` (left out), `VT_writing_rules.md` (generalised into `claude/HUB_rules.md` in step 5), `check_manuscript_doc_VT.py` (into `hub/check_report.py`), `test_check_manuscript_doc_VT.py` (into `tests/planted_errors/`), `write_with_keys_VT.py` (into `hub/write_with_keys.py`). They were carried over through a chat and are sources for generalisation, not byte-exact references. Their fixtures (draft 1 of the VT manuscript and its keys file) are not included; the hub builds its own fixture from the full report of the golden VT case.

**ESS v1.39 against the ESS preprint (version 2).** The two texts were compared word by word from the title to the end of the Discussion (98% of the tokens identical, 81 regions of difference), and sections 2.3.1 (the measures), 2.3.2 (the questions), 2.4 (uncertainty and weights) and 3 (results) separately.

| Kind of difference | Where | Effect on the measures, the six questions or the golden ESS values |
|---|---|---|
| Names of the supplements: SI-A, SI-B, SI-C, SI-D and SI-1 to SI-8 became S1 to S4 Text, S1 File (SI-1 to SI-7) and S2 File (SI-8, the toy spreadsheet) | Throughout | None. Formula references in the hub cite S2 Text, whose sections B.1 to B.7 keep their numbers |
| Abstract reworded: the three components spelled out, abbreviations removed, "and elsewhere" added | Abstract | None; no number changed |
| Ethics statement expanded, access date of the ESS files added | 2.1 | None |
| The stratum table is no longer distributed; S1 File holds the program that builds it | 2.1, 2.2 | None for the values; it is why the golden ESS test reads the table from a path |
| The weighted Stata results, unverified in v1.39, gave the same point estimates as Python and R | 2.5 | None |
| Statement on the use of generative AI added | 2.5 | None |

Sections 2.3.1, 2.3.2, 2.4 and 3 differ only in the names of the supplements and in hyphenation: every number and every sentence of the measures, the six questions and the results is the same in v1.39 and the preprint. The golden ESS values are therefore those of the preprint, and v1.39 adds no difference to list. The comparison with ESS v1.23 (the base of `SI-2c_ESS_validation.txt`) belongs to golden ESS test (b) in step 3.

## 12. Decisions (Johan, 2026-11-20)

1. Mapping approved, with `hub/tables.py`, the changes of 5.2 and the terms of the ESS preprint (keys keep their names; labels and text follow the preprint).
2. The VT tools and ESS v1.39 supplied as project files; v1.39 checked against the preprint (section 11).
3. Go for the tags `v1.9.0` and `v1.10.0` of `smaihda` and for the pin v1.10.0; commit layout approved. `CITATION.cff` of `smaihda`: the six authors of the S-MAIHDA preprint in its order, with ORCID iDs, and the preprint as preferred citation. `CITATION.cff` of `smaihda-hub`: Johan Öberg; the README thanks Juan Merlo and Raquel Perez-Vicente; the preferred citation is added when the waiting-time study is published.
4. `third_party/` approved, with its own `LICENSES.md` and the README's licence statement extended to it. The ESS stratum table never goes there.
5. Golden VT values in `data/golden_vt/`, CC BY 4.0, attribution to the waiting-time study (Öberg, Perez Vicente, Midlöv, Merlo), noted as unpublished results until the study is submitted or posted.
6. The S8 toy spreadsheet as a hand-computed test and `text_numbers_decomposition.py` as a check of `hub/derived.py` on the Malmö table: both test references, never sources of the hub's computations.
7. Weighting path tested where the ESS table is supplied, not in GitHub Actions. SI-3b out of v1.0.0, stated in the changelog.
8. Anomaly rule: an area-period is flagged when its share of the national total of the same period deviates from the area's median share (thresholds 50% and 200%, configurable). The data report also shows the national series by period, so that a change that hits all areas at once stays visible.
9. Södermanland September 2025 is an expected flag in both phases (Socialstyrelsen confirmed the change of record system for the region). "Child and adolescent psychiatry" was an error in the build prompt: it is a definition of the published statistics that concerns only the text of the waiting-time study, with no logic to remove.
