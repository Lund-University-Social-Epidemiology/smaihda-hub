# TEST_REPORT

Produced by `tests/run_tests.sh all` on 2026-11-21 14:00 UTC from commit `99c090a28d493edd203d0c23c341d40d68c66bc5` of smaihda-hub, working tree clean.

Engine: the submodule `engine/` at `1ec2dc474f74bae9e6f8060f2b075ee85328a6a8`.

Environment: engine_commit: 1ec2dc474f74bae9e6f8060f2b075ee85328a6a8; python: 3.13.18; numpy: 2.5.3; scipy: 1.18.1; pandas: 3.0.5; matplotlib: 3.11.2; openpyxl: 3.1.5; yaml: 6.0.3; docx: 1.2.0; playwright: 1.63.0; R: 4.3.3; lme4: 1.1.35.1.

Result: 14 passed, 0 failed, 0 skipped, of 14 tests (13 minutes).

| Test | Group | What it checks | Status | Summary line |
|---|---|---|---|---|
| `unit/test_keys` | fast | The key system of hub/keys.py: keys and their formats, arrays, spec keys, the keys file (38 checks). | PASS | unit/test_keys: 38 of 38 checks passed |
| `golden_malmo/test_malmo` | fast | The Malmö stratum table of the S-MAIHDA preprint (S5 File): the R engine reproduces the output published as S6 Text, text_numbers_decomposition.py (S6 File) confirms the numbers of the text from the hub's derived quantities, and the hub runs end to end with every check passed. | PASS | golden_malmo/test_malmo: 15 of 15 checks passed (output in /tmp/malmo_dawdvl3q) |
| `synthetic/test_synthetic` | fast | Known structure, with tolerances set before the run: equal shares give coAUC* and coAUC within 1.5 points of 50 and a corrected VPC* within 0.1 points of 0; additive shares give a CMI of at most 1.0%; modification placed in two named strata gives them the largest |modification component|, with their signs. Second structure: a long table with 7 areas, 3 dimensions, 4 quarters, masked cells and an area-quarter not reported (level publication), and respondent records with a survey weight that aggregate to a known stratum table; both run end to end with every check of the full report and the report sheet passed. | PASS | synthetic/test_synthetic: 21 of 21 checks passed (output in /home/claude/work/tests_final/synthetic_test_synthetic) |
| `s8_toy/test_toy` | fast | The toy example of S8 File (3 areas by 2 strata): the hub, run end to end, gives every measure, variance and cell value that the spreadsheet computes by formula, within 1e-9, and the check cells of the spreadsheet are 0. | PASS | s8_toy/test_toy: 47 of 47 checks passed (output in /home/claude/work/tests_final/s8_toy_test_toy) |
| `planted_errors/test_planted_errors` | fast | Errors planted in a correct full report, keys file, report sheet, figures keys and toolkit must be caught; the counts by kind are given below. | PASS | planted_errors: 33 checks: 24 of 24 planted errors caught, 1 of 1 swapped numbers warned (CONTEXT), 8 of 8 clean controls passed; 33 of 33 checks passed (output in /home/claude/work/tests_final/planted_errors_test_planted_errors) |
| `golden_vt/test_build` | golden | From the raw extract of 17 September 2026: the stratum tables, margins, masking and data report of the VT package v1.9.1, with the confirmed record-system changes flagged (Södermanland September 2025 in both phases, Blekinge treatment February and March 2026). | PASS | golden_vt/test_build: 47 of 47 checks passed |
| `golden_vt/test_engine` | golden | The pinned engine, the R twin and the derived quantities reproduce the VT package v1.9.1 exactly (point estimates and interval limits as floating-point numbers, printed lines); Python and R agree to 8 decimals on every point estimate. | PASS | golden_vt/test_engine: 25 of 25 checks passed (output in /home/claude/work/tests_final/golden_vt_test_engine) |
| `golden_vt/test_sensitivity` | golden | The masking handlings H2 to H6 reproduce those of the VT package v1.9.1. | PASS | golden_vt/test_sensitivity: 21 of 21 checks passed (output in /home/claude/work/tests_final/golden_vt_test_sensitivity) |
| `golden_vt/test_results` | golden | The locked results reproduce every kept scalar of VT_results_locked.json (v1.9.1), value and interval limits, and its arrays, with ==; the values of the glmer fits of the random-effects comparison, fixed by pattern, pass when they are identical at the precision at which the reports print them and within a relative difference of 1e-5 (floor 1e-12), since the optimiser stops at a convergence tolerance; every key is in the catalogue; KEYS.md is generated from the code; the Stata kit's expected values equal those of the VT do-file (the kit is not run in Stata). | PASS | golden_vt/test_results: 32 of 32 checks passed; 644 glmer values compared (36 printed in the reports), 0 differ from VT, largest relative difference 0.0e+00, 0 beyond 1e-5, 0 changed at the printed precision (output in /home/claude/work/tests_final/golden_vt_results) |
| `readme_run/test_readme` | golden | Without Claude: the command of the README on the golden VT spec ends with every check passed, its package holds the full report, the report sheet, the keys, the log and the manifest, its locked results equal those of golden_vt/test_results with ==, and the precision at which its reports print the glmer values is the one that golden_vt/test_results applies. | PASS | readme_run/test_readme: 5 of 5 checks passed (output in /home/claude/work/tests_final/readme_run_test_readme) |
| `engine_version/diff_results` | golden | The golden VT and Malmö cases under smaihda v1.9.0 (6daa022) and v1.10.0 (1ec2dc4), in Python and R: every estimate compared with a tolerance of 1e-9 (a larger difference counts as a change) and every printed line word by word; a change at the printed precision would stop the release. | PASS | engine_version/diff_results: 0 changed values or lines, 0 at the printed precision (output in /home/claude/work/tests_final/engine_version_diff_results) |
| `golden_ess/test_programs` | golden | The programs of the ESS supplement (SI-2, SI-4, SI-4b, SI-5), run with the pinned engine on the ESS stratum table, reproduce the published outputs line by line (the line naming the R and lme4 versions of SI-4b aside). | PASS | golden_ess/test_programs: 5 of 5 published outputs reproduced line by line with the pinned engine; 0 failures |
| `golden_ess/test_derived` | golden | hub/derived.py reproduces the numbers of the text of the ESS preprint (version 2), starting from the 78 of SI-2c's validation against v1.23; the numbers that differ between v1.23 and the preprint are listed with their reasons. | PASS | golden_ess/test_derived: 115 of 115 numbers of the preprint text reproduced |
| `golden_ess/test_weighted` | golden | The weighting path of v1.10.0: the hub's weighted versions reproduce the published ESS SI-3 output (three outcomes, unweighted and two weights, point estimates and interval limits). | PASS | golden_ess/test_weighted: 9 of 9 checks passed |

## Notes of the tests

- `golden_vt/test_results`: glmer values that differ from VT, by key: none
- `golden_vt/test_results`: glmer scalars that differ from VT: 0; array values: 0

## Planted errors

The suite holds 33 checks: 24 planted errors that must fail, 1 pair of swapped numbers that must give the CONTEXT warning, and 8 clean controls that must pass.

- Planted errors: `typed_number`, `deleted_number`, `stale_key`, `unknown_key`, `semicolon`, `em_dash`, `number_word`, `bare_AUC`, `superseded_term`, `unknown_citation`, `formula_not_generated`, `typed_number_in_table`, `contextual_AUC_in_text`, `sheet_typed_number`, `sheet_contextual_AUC`, `figure_value_changed`, `figure_label_changed`, `small_stratum_against_rule`, `small_stratum_unrecorded`, `small_sentence_untrue`, `key_outside_catalogue`, `spec_changed_after_lock`, `manifest_file_differs`, `engine_commit_differs`.
- Warning: `swapped_numbers`.
- Clean controls: `clean`, `working_appendix_ignored`, `references_ignored`, `sheet_clean`, `figures_clean`, `spec_unchanged_after_lock`, `manifest_matches`, `engine_commit_pinned`.

## One-off comparisons of build chat 5 (not repeated by these tests)

Made in the build work area with the VT package v1.9.1, which the repository does not hold; no fixture was added, so they cannot be repeated from the repository:

- hub Table 1 against `tables/Table1.md` of the VT package v1.9.1: 396 values of 44 rows, exact equality (the VT column of patient-chosen waiting left out)
- hub Table 3b (treatment) against `tables/Table3_tr.md`: exact equality of every value
- hub Tables A1 and A2 against `tables/TableA_fv.md` and `tables/TableA_tr.md`: 308 cells each, exact equality with the masked counts
- hub Table 6 against `tables/Table6.md`: every value of VT present; the hub adds K to the row of Question 2
- hub Figure 3b of treatment against `SI-6_Figures/fig3b_deviations_heatmap_treatment.png`: visual comparison (values, bold cells, dotted outlines, empty cells)

## Not tested

- The Stata validation kit (hub/stata_kit.py) is generated and its expected values are checked against the VT do-file, but it is not run in Stata before the release (Johan, 2026-11-20). The VT results it would check are identical to those validated in Stata on 2026-10-20.
- The weighting path of engine v1.10.0 is tested only where the ESS stratum table is supplied (golden_ess/test_weighted), never in GitHub Actions; the synthetic microdata test runs a weighted version end to end without a published reference.
- SI-3b of the ESS supplement (bootstrap of the individual records) needs the ESS records and is not part of v1.0.0.
- The patient-chosen sensitivity analysis of VT is out of scope (withdrawn in VT, rerun pending).
