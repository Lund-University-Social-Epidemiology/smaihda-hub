# Key catalogue of smaihda-hub

Generated from `hub/catalogue.py` (`python -m hub.catalogue > KEYS.md`). Do not edit by hand.

Every scalar of `<ID>_results_locked.json` has a key that matches one pattern below. In a report a key is written `{key|spec}` (`hub/keys.py`); the formats a unit allows are listed at the end. A key keeps its name across releases; a renamed or removed key is a major version.

Placeholders: `<o>` outcome alias of the spec; `<v>` tag of a sensitivity version (H2 to H6, a tag of `sensitivity_extra`, a weight prefix); `<m>` one of `prevalence`, `VPC_ASD_crude`, `CCI_crude`, `VPC_ASD_std_uncorr`, `VPC_ASD_std_corr`, `VPC_A_std_corr`, `CCI_std_corr`, `AUC`, `AUC_area`, `AUC_s`, `AUC_area_ear`, `decomp_CCI`, `decomp_G`, `decomp_CMI`; `<dim>` a sociodemographic dimension; `<k>` the position of a category, from 1; `<V>` one of `V_A`, `V_SD`, `V_I`, `V_A_s`, `V_SD_s`, `V_I_s`, `V_A_c`, `V_SD_c`; `<b>` one of `AUC_s`, `AUC_area_s`, `coAUC_EAR`, `AUC`, `AUC_area`; `<ctx>` `strata` or `area`, the contexts of the random-effects comparison; `<s>` `sm` (simple means) or `re` (random effects). "area" stands for the area label of the spec (region, country, municipality).

References: ESS, the ESS preprint (version 2) and its sections and tables; B.0 to B.7, the sections of its S2 Text; S4 Text, its comparison with random-effects MAIHDA; engine, the printed label of smaihda.

The column Designs gives the designs in which a key exists (v1.5.0): `two_level` (areas crossed with sociodemographic strata), `areas` (the areas alone) and `strata` (the sociodemographic strata alone). With one grouping the groups are the cells, and the keys of Questions 2 and 4 and of the level held at one value do not exist; `hub/build_results.py` and `hub/check_report.py` refuse them. The keys of a table read from a PDF (`build.pdf_*`) exist only with one grouping, since V26 refuses such a table in `two_level`.

| Key | Unit | Definition | Reference | Program | Designs |
|---|---|---|---|---|---|
| `periods.n` | count | Periods in the source file | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `periods.first` | period | First period in the source file | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `periods.last` | period | Last period in the source file | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `periods.analysis_n` | count | Periods of the analysis (period.periods of the spec, each with a reported stratum) | data report | `hub/build_results.py` | two_level, areas, strata |
| `periods.analysis_first` | period | First period of the analysis, in the order of the source file | data report | `hub/build_results.py` | two_level, areas, strata |
| `periods.analysis_last` | period | Last period of the analysis, in the order of the source file | data report | `hub/build_results.py` | two_level, areas, strata |
| `build.period_count_test_pass` | flag | The periods of the analysis equal those of the spec | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `build.extract_date` | date | Extract date of the source (spec source.extract_date) | spec | `hub/build_results.py` | two_level, areas, strata |
| `build.source_title` | text | Title of the source file | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `build.pdf_rows` | count | Rows read from the table of the published PDF (spec source.pdf_table; hub/pdf_table.py, v1.5.0) | data report | `hub/build_strata.py (SI-7)` | areas, strata |
| `build.pdf_shares_pass` | flag | Every row's share n/N reproduces its printed percentage at the printed precision (v1.5.0) | data report | `hub/build_strata.py (SI-7)` | areas, strata |
| `build.pdf_total_pass` | flag | The rows of the published table sum to its printed total, n and N, and its printed percentage is reproduced (v1.5.0) | data report | `hub/build_strata.py (SI-7)` | areas, strata |
| `build.margins` | text | Origin of the totals and margins of the build: published (by the source), strata (built by the hub as sums of the strata, margins.generate of the profile) or records (built from the records by the microdata reader); with strata or records the keys and fields named published hold the built totals (v1.4.0) | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `build.cells_count` | count | Cells of the source file holding a count, all rows and periods | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `build.cells_masked` | count | Cells of the source file masked by the publisher (code of the profile) | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `build.cells_unreported` | count | Cells of the source file not reported (code of the profile) | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.K_n_gt_0` | count | Strata with at least one individual after complete case | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.N` | count | Individuals analysed (complete case) | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.cases` | count | Cases analysed (complete case) | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.published_national_total` | count | Published national total of the included periods; the total built by the hub where build.margins is strata or records | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.published_national_cases` | count | Published national cases of the included periods; the cases built by the hub where build.margins is strata or records | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.area_periods` | count | Area-periods of the analysis (areas times periods) | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.area_periods_nonreported` | count | Area-periods not reported by the area | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.area_periods_reported` | count | Area-periods reported | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.area_periods_masking` | count | Area-periods with at least one masked stratum cell | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.stratum_periods_masked` | count | Stratum-periods masked by the publisher | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.masked_n` | count | Masked individuals, derived from the area margins | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.masked_cases` | count | Masked cases, derived from the area margins | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.masked_share` | percent | Masked individuals as a share of the published national total | data report | `hub/build_results.py` | two_level, areas, strata |
| `<o>.build.n_periods_in_analysis` | count | Periods with at least one reported stratum | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.checksum_pass` | flag | The checksums of the spec hold (K, N, cases, share) | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.nonreported_list` | periods | The area-periods not reported, as 'area period, ...' | data report | `hub/build_results.py` | two_level, areas, strata |
| `<o>.build.empty_strata` | count | Strata with no individual after complete case | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.table_rows` | count | Rows of the stratum table (the full area by stratum grid) | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.strata_below_minn` | count | Strata with 0 < n < minn | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.smallest_n` | count | Size of the smallest occupied stratum | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.smallest_area` | text | Area of the smallest occupied stratum | data report | `hub/build_results.py` | two_level, areas |
| `<o>.build.smallest_sd` | stratum | Sociodemographic stratum of the smallest occupied stratum | data report | `hub/build_results.py` | two_level, strata |
| `<o>.build.additivity_checked` | count | Area-periods with every stratum cell visible, where the margins can be added up | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.additivity_pass` | count | Of these, area-periods whose strata add up to the published area margin | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.outside_grid_n` | count | Individuals in the published totals outside the stratum grid, not analysed (spec outcomes[].outside_grid) | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.outside_grid_cases` | count | Cases in the published totals outside the stratum grid, not analysed | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.outside_grid_share` | percent | Individuals outside the stratum grid as a share of the published national total | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.outside_grid_area_periods` | count | Area-periods whose area total holds individuals outside the stratum grid | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.outside_grid_list` | periods | The area-periods with individuals outside the stratum grid, as 'area period, ...' ('area, ...' with one period) | data report | `hub/build_results.py` | two_level, areas, strata |
| `<o>.build.additivity_outside_grid` | count | Area-periods with every stratum cell visible whose area margin also counts individuals outside the stratum grid | data report | `hub/build_strata.py (SI-7)` | two_level, areas, strata |
| `<o>.build.left_out_n` | count | Individuals of the area-periods left out on the user's decision, from the published area totals (spec exclude_area_periods) | data report | `hub/build_strata.py (SI-7)` | two_level, areas |
| `<o>.build.left_out_cases` | count | Cases of the area-periods left out on the user's decision | data report | `hub/build_strata.py (SI-7)` | two_level, areas |
| `<o>.build.left_out_share` | percent | Individuals left out on the user's decision as a share of the published national total | data report | `hub/build_strata.py (SI-7)` | two_level, areas |
| `<o>.build.left_out_area_periods` | count | Area-periods left out on the user's decision | data report | `hub/build_strata.py (SI-7)` | two_level, areas |
| `<o>.build.anomaly_share_flags` | count | Area-periods flagged by the rule on the share of cases: the difference from the national share of the period, against its median for the area (settings.anomaly_share), with more than one period (v1.4.0) | data report | `hub/build_strata.py (SI-7)` | two_level, areas |
| `<o>.build.level_shifts` | count | Areas with periods on both sides of a known break, whose level shift of the difference from the national share is reported (v1.4.0) | data report | `hub/build_strata.py (SI-7)` | two_level, areas |
| `<o>.build.level_shift_flags` | count | Of these, the level shifts flagged by the limits of settings.anomaly_share (v1.4.0) | data report | `hub/build_strata.py (SI-7)` | two_level, areas |
| `<o>.build.left_out_areas` | count | Areas left out as a whole on the user's decision, every period (v1.4.0) | data report | `hub/build_strata.py (SI-7)` | two_level, areas |
| `<o>.build.left_out_list` | periods | The area-periods left out on the user's decision, as 'area period, ...' ('area, ...' with one period) | data report | `hub/build_results.py` | two_level, areas |
| `<o>.build.anomaly_flags` | count | Area-periods flagged by the anomaly rule of the data report (reported, not acted on) | data report | `hub/build_strata.py (SI-7)` | two_level, areas |
| `<o>.VPC_A` | percent | VPC of the area, crude, with its interval | engine 'VPC_A, crude'; B.3 | `hub/run_engine.py (SI-2)` | two_level |
| `<o>.VPC_SD` | percent | VPC of the sociodemographic strata within areas, crude | engine 'VPC_SD, crude'; B.3 | `hub/run_engine.py (SI-2)` | two_level |
| `<o>.VPC_ASD` | percent | VPC of the area-sociodemographic strata, crude | engine 'VPC/ICC_A+SD, crude'; B.3 | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.GCCI` | percent | CCI, crude | engine 'CCI, crude'; B.3 | `hub/run_engine.py (SI-2)` | two_level |
| `<o>.VPC_A_s` | percent | VPC* of the area, standardised, uncorrected | engine 'VPC_A std, uncorrected'; B.3 | `hub/run_engine.py (SI-2)` | two_level |
| `<o>.VPC_A_c` | percent | VPC* of the area, standardised, corrected for binomial noise | engine 'VPC_A std, corrected'; ESS 2.3.1; B.3 | `hub/run_engine.py (SI-2)` | two_level |
| `<o>.VPC_SD_s` | percent | VPC* of the sociodemographic strata, uncorrected | engine 'VPC_SD std, uncorrected'; B.3 | `hub/run_engine.py (SI-2)` | two_level |
| `<o>.VPC_SD_c` | percent | VPC* of the sociodemographic strata, corrected | engine 'VPC_SD std, corrected'; B.3 | `hub/run_engine.py (SI-2)` | two_level |
| `<o>.VPC_ASD_s` | percent | VPC* of the area-sociodemographic strata, uncorrected | engine 'VPC/ICC_A+SD std, uncorr'; B.3 | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.VPC_ASD_c` | percent | VPC* of the area-sociodemographic strata, corrected | engine 'VPC/ICC_A+SD std, corrected'; ESS 2.3.1; B.3 | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.GCCI_s` | percent | CCI, standardised, uncorrected | engine 'CCI, std, uncorrected'; B.3 | `hub/run_engine.py (SI-2)` | two_level |
| `<o>.GCCI_c` | percent | CCI, standardised, corrected | engine 'CCI, std, corrected'; B.3 | `hub/run_engine.py (SI-2)` | two_level |
| `<o>.AUC` | percent | CoAUC of the area-sociodemographic strata | engine 'coAUC (A-SD strata)'; ESS 2.3.1; B.4 | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.AUC_area` | percent | CoAUC of the area | engine 'coAUC (area level)'; ESS 2.3.1; B.4 | `hub/run_engine.py (SI-2)` | two_level |
| `<o>.AUC_s` | percent | CoAUC* of the area-sociodemographic strata (all strata of the same size) | engine 'coAUC* (A-SD strata)'; ESS 2.3.1; B.3 | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.AUC_area_s` | percent | CoAUC* of the area (all areas of the same size) | engine 'coAUC* (area, size)'; ESS 2.3.1; B.3 | `hub/run_engine.py (SI-2)` | two_level |
| `<o>.CCI` | percent | CCI, contextual clustering of inequalities (decomposition, standardised) | engine 'CCI clustering'; ESS 2.3.1; B.3 | `hub/run_engine.py (SI-2)` | two_level |
| `<o>.G` | percent | G, additive shared gradient (decomposition) | engine 'G additive'; ESS 2.3.1; B.3 | `hub/run_engine.py (SI-2)` | two_level |
| `<o>.CMI` | percent | CMI, contextual modification of inequalities (decomposition, noise-corrected) | engine 'CMI modification'; ESS 2.3.1; B.3 | `hub/run_engine.py (SI-2)` | two_level |
| `<o>.coAUC_EAR` | percent | CoAUC*EAR of the area (areas and strata as if of the same size), with the engine's interval | engine 'coAUC*EAR (area)'; ESS 2.3.1; B.3 | `hub/run_engine.py (SI-2)` | two_level |
| `<o>.coAUC_EAR_SI2b` | percent | CoAUC*EAR computed by the check SI-2b with its own function and the same replicates | SI-2b | `hub/run_engine.py (SI-2)` | two_level |
| `<o>.N` | count | Individuals in the occupied cells | engine | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.cases` | count | Cases in the occupied cells | engine | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.K_all` | count | Occupied cells | engine 'cells: occupied' | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.K_std` | count | Cells with n >= minn (the standardised block) | engine 'with n >= minn' | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.N_excl` | count | Individuals excluded from the standardised block (cells with n < minn) | engine | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.median_n` | count | Median cell size | engine | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.min_n` | count | Smallest cell size | engine | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.n_lt10` | count | Cells with fewer than 10 individuals | engine | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.n_lt30` | count | Cells with fewer than 30 individuals | engine | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.cells_p0` | count | Cells with no case | engine | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.step4_sig` | count | Cells whose Wilson interval excludes the crude share of their area (the engine's step 4) | engine 'STEP 4 deviations'; B.6 | `hub/run_engine.py (SI-2)` | two_level |
| `<o>.grid` | count | Cells of the full grid (areas times sociodemographic strata) | engine | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.prevalence` | percent | Population prevalence: the crude overall share of cases | ESS Table 6 Q1 | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.pstar` | percent | P*, the reference: the plain mean of the stratum proportions | ESS 2.3.1; B.1 | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.sens` | percent | Sensitivity of the classification at the threshold (crude overall share) | engine 'sensitivity'; ESS Table 6 Q6; B.4 | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.spec` | percent | Specificity of the classification at the threshold | engine 'specificity'; ESS Table 6 Q6; B.4 | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.ppv` | percent | Positive predictive value of the classification | engine 'positive predictive value'; ESS Table 6 Q6 | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.TP` | count | True positives: cases in the strata flagged high-risk | engine 'TP' | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.FP` | count | False positives: non-cases in the strata flagged high-risk | engine 'FP' | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.FN` | count | False negatives: cases outside the strata flagged high-risk | engine 'FN' | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.TN` | count | True negatives | engine 'TN' | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.n_flag` | count | Strata flagged high-risk (share at or above the threshold) | engine 'strata flagged high-risk' | `hub/run_engine.py (SI-2)` | two_level, areas, strata |
| `<o>.comp.<V>` | variance | Variance component of the decomposition (V_A, V_SD, V_I and their standardised and corrected forms) | engine decompose(); B.3 | `hub/run_engine.py (SI-2)` | two_level |
| `<o>.band.<b>` | text | Band of the measure by ESS Table 5 (S-MAIHDA Table 1, after Merlo, Wagner and Leckie 2019): absent, very small, small, moderate, large, very large; an approximate guide | ESS Table 5 | `hub/build_results.py` | by measure (see the rules) |
| `<o>.AUC_added_by_SD` | points | CoAUC of the area-sociodemographic strata minus coAUC of the area | ESS 2.3.2 Q5 | `hub/build_results.py` | two_level |
| `<o>.AUC_s_minus_AUC` | points | CoAUC* minus coAUC, area-sociodemographic strata | ESS 2.3.1 | `hub/build_results.py` | two_level, areas, strata |
| `<o>.AUC_area_s_minus_EAR` | points | CoAUC* of the area minus coAUC*EAR (the part of the general contextual effect that comes from composition) | ESS 2.3.2 Q3 | `hub/build_results.py` | two_level |
| `<o>.decomp_sum` | percent | CCI + G + CMI | B.3 | `hub/build_results.py` | two_level |
| `<o>.VPC_ASD_share_area` | percent | VPC* of the area as a share of VPC* of the area-sociodemographic strata, both corrected | B.3 | `hub/build_results.py` | two_level |
| `<o>.d.N` | count | Individuals | B.0 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.cases` | count | Cases | B.0 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.noncases` | count | Non-cases | B.0 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.prevalence` | percent | Crude overall share | B.0 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.K` | count | Occupied cells | B.0 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.n_areas` | count | Areas in the analysis | B.0 | `hub/derived.py (SI-2c)` | two_level, areas |
| `<o>.d.n_sd` | count | Sociodemographic strata in the analysis | B.0 | `hub/derived.py (SI-2c)` | two_level, strata |
| `<o>.d.pstar` | percent | P*, plain mean of the stratum proportions | ESS 2.3.1; B.1 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.pstar_mean_of_ears` | percent | Plain mean of the area EARs (equals p* in a complete design) | B.1 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.median_n` | count | Median cell size | B.0 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.min_n` | count | Smallest cell size | B.0 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.max_n` | count | Largest cell size | B.0 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.n_small` | count | Cells smaller than settings.small_stratum (30 by default), left out of the ranges of the text | ESS 2.3.1 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.K_large` | count | Cells of at least settings.small_stratum individuals | ESS 2.3.1 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.n_lt10` | count | Cells with fewer than 10 individuals | B.0 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.K_std` | count | Cells with n >= settings.minn, the strata of the size-standardised decomposition (equals the engine's K_std) | engine v1.6.2 note; B.0 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.n_below_minn` | count | Cells with n < settings.minn, left out of the measures that give every stratum the same weight, as in the engine | engine v1.6.2 note; B.0 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.N_below_minn` | count | Individuals in the cells with n < settings.minn (equals the engine's N_excl) | engine v1.6.2 note; B.0 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.cells_p0` | count | Cells with no case | B.0 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.crude_min` | percent | Lowest crude share of an area | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level, areas |
| `<o>.d.crude_min_area` | text | The area with the lowest crude share | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level, areas |
| `<o>.d.crude_max` | percent | Highest crude share of an area | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level, areas |
| `<o>.d.crude_max_area` | text | The area with the highest crude share | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level, areas |
| `<o>.d.crude_ratio` | ratio | Highest over lowest crude share of an area | ESS 2.3.2 Q1 | `hub/build_results.py` | two_level, areas |
| `<o>.d.sd_pooled_min` | percent | Lowest share of a sociodemographic stratum, areas pooled | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level, strata |
| `<o>.d.sd_pooled_min_sd` | stratum | The sociodemographic stratum with the lowest pooled share | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level, strata |
| `<o>.d.sd_pooled_max` | percent | Highest share of a sociodemographic stratum, areas pooled | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level, strata |
| `<o>.d.sd_pooled_max_sd` | stratum | The sociodemographic stratum with the highest pooled share | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level, strata |
| `<o>.d.cell_large_min` | percent | Lowest share of a cell of at least small_stratum individuals | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.cell_large_min_area` | text | Its area | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level, areas |
| `<o>.d.cell_large_min_sd` | stratum | Its sociodemographic stratum | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level, strata |
| `<o>.d.cell_large_max` | percent | Highest share of a cell of at least small_stratum individuals | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.cell_large_max_area` | text | Its area | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level, areas |
| `<o>.d.cell_large_max_sd` | stratum | Its sociodemographic stratum | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level, strata |
| `<o>.d.cell_min` | percent | Lowest share of any cell | B.6 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.cell_min_lo` | percent | Lower limit of its Wilson interval | B.6 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.cell_min_hi` | percent | Upper limit of its Wilson interval | B.6 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.cell_min_n` | count | Its individuals | B.6 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.cell_min_cases` | count | Its cases | B.6 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.cell_min_area` | text | Its area | B.6 | `hub/derived.py (SI-2c)` | two_level, areas |
| `<o>.d.cell_min_sd` | stratum | Its sociodemographic stratum | B.6 | `hub/derived.py (SI-2c)` | two_level, strata |
| `<o>.d.n_raised` | count | Areas whose EAR is above their crude share (composition gap positive) | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.n_lowered` | count | Areas whose EAR is below their crude share | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.raised_max` | points | Largest positive composition gap, EAR minus crude share | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.raised_max_area` | text | Its area | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.lowered_max` | points | Largest negative composition gap | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.lowered_max_area` | text | Its area | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.mean_gap` | points | Mean composition gap over the areas | ESS 2.3.2 Q1 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.ear_min` | percent | Lowest area EAR (equivalent average rate: plain mean of the area's stratum proportions) | ESS 2.3.1; B.1 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.ear_min_area` | text | Its area | ESS 2.3.1 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.ear_max` | percent | Highest area EAR | ESS 2.3.1; B.1 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.ear_max_area` | text | Its area | ESS 2.3.1 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.ard_min` | points | Lowest area ARD*, EAR minus p* | ESS 2.3.1; ESS Table 6 Q1; B.2 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.ard_max` | points | Highest area ARD*, EAR minus p* | ESS 2.3.1; ESS Table 6 Q1; B.2 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.delta_min` | points | Lowest shared stratum ARD component (delta): mean over the areas of a stratum's deviation from the EAR of its area | ESS 2.3.1; ESS Table 6 Q1; B.2 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.delta_min_sd` | stratum | Its sociodemographic stratum | ESS Table 6 Q1 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.delta_max` | points | Highest shared stratum ARD component (delta) | ESS 2.3.1; ESS Table 6 Q1; B.2 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.delta_max_sd` | stratum | Its sociodemographic stratum | ESS Table 6 Q1 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.Delta_topsd_min` | points | In the stratum with the highest delta, the lowest stratum ARD (Delta = p minus EAR) over cells of at least small_stratum | ESS 2.3.2 Q2; B.2 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.Delta_topsd_min_area` | text | Its area | ESS 2.3.2 Q2 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.Delta_topsd_max` | points | In the same stratum, the highest stratum ARD | ESS 2.3.2 Q2; B.2 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.Delta_topsd_max_area` | text | Its area | ESS 2.3.2 Q2 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.gamma_sig` | count | Stratum ARD modification components (gamma) more than 1.96 SE from zero | ESS 2.3.2 Q2; ESS Table 6 Q2; B.6 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.gamma_sig_chance` | count | The number expected by chance alone, 5% of the cells | ESS 2.3.2 Q2 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.gamma_min` | points | Lowest modification component gamma | B.2 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.gamma_max` | points | Highest modification component gamma | B.2 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.floor_cells` | count | Cells whose expected share (EAR + delta) is negative: the floor of the scale | ESS 2.3.2 Q2; B.3(b) | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.floor_share_Vcmi` | percent | Share of the modification variance carried by the floor cells | ESS 2.3.2 Q2; B.3(b) | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.n_areas_ear_below_mindelta` | count | Areas whose EAR is below minus the lowest delta | B.3(b) | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.gamma_rowmean_absmax` | points | Largest absolute mean of gamma over an area (zero up to rounding) | B.2 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.gamma_rowmean_absmax_area` | text | Its area | B.2 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.gamma_colmean_absmax` | points | Largest absolute mean of gamma over a sociodemographic stratum (zero by construction) | B.2 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.gamma_msq_top_sd` | stratum | The sociodemographic stratum with the largest mean squared gamma | ESS Section 3 Q2 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.gamma_msq_top` | x100 | Its mean squared gamma, times 100 (proportions squared) | ESS Section 3 Q2 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.gamma_msq_twin_sd` | stratum | The stratum paired with it over twin_dimension (none when no pair is formed) | rule D5 of hub/derived.py | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.gamma_ear_corr_top_sd` | correlation | In that stratum, correlation of gamma with the EAR of the area | B.3(b) | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.gamma_ear_corr_all` | correlation | Over all cells, correlation of gamma with the EAR of the area | B.3(b) | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.dev_std_wilson` | count | Cells whose Wilson interval excludes the EAR of their area | B.6 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.dev_std_wald` | count | Cells whose stratum ARD exceeds 1.96 Wald SE | B.6 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.dev_crude_wilson` | count | Cells whose Wilson interval excludes the crude share of their area (the engine's step 4) | B.6 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.dev_crude_wald` | count | Cells whose deviation from the crude share of their area exceeds 1.96 Wald SE | B.6 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.dev_std_wilson_large` | count | As dev_std_wilson, cells of at least small_stratum | B.6 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.dev_crude_wilson_large` | count | As dev_crude_wilson, cells of at least small_stratum | B.6 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.crude_chain_area` | percent | Crude chain: variance of the crude area shares around p*, as a share of the between-stratum variance | B.1 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.crude_chain_common` | percent | Crude chain: variance of the common crude differences (delta') | B.1 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.crude_chain_mod` | percent | Crude chain: variance of the crude modifications (gamma') | B.1 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.crude_chain_sum` | percent | Sum of the three shares of the crude chain | B.1 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.std_unc_cci` | percent | Standardised, uncorrected CCI: variance of the EARs around p* over the between-stratum variance | B.3 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.std_unc_g` | percent | Standardised, uncorrected G | B.3 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.std_unc_cmi` | percent | Standardised, uncorrected CMI | B.3 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.std_unc_sum` | percent | Sum of the three uncorrected shares | B.3 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.corr_gammaprime_gamma` | correlation | Correlation of the crude modifications gamma' with gamma | B.1 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.mean_deltaprime` | points | Mean of the common crude differences delta' | B.1 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.tjur_crude_cases` | percent | Tjur reading, crude: mean predicted share among cases | B.3(a) | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.tjur_crude_noncases` | percent | Tjur reading, crude: mean predicted share among non-cases | B.3(a) | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.tjur_crude_diff` | percent | Their difference, equal to the crude VPC of the area-sociodemographic strata | B.3(a) | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.tjur_std_cases` | percent | Tjur reading, standardised: mean predicted share among cases | B.3(a) | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.tjur_std_noncases` | percent | Tjur reading, standardised: among non-cases | B.3(a) | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.tjur_std_diff` | percent | Their difference, equal to the uncorrected VPC* | B.3(a) | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.VPC_ASD_noise` | percent | Binomial noise removed by the correction: VPC* uncorrected minus corrected | B.3 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.VPC_A_crude` | percent | VPC of the area, crude (as the engine) | B.3 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.VPC_ASD_crude` | percent | VPC of the area-sociodemographic strata, crude | B.3 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.VPC_A_std_unc` | percent | VPC* of the area, uncorrected | B.3 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.VPC_ASD_std_unc` | percent | VPC* of the strata, uncorrected | B.3 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.VPC_A_std_c` | percent | VPC* of the area, corrected | B.3 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.VPC_ASD_std_c` | percent | VPC* of the strata, corrected | B.3 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.VPC_SD_std_c` | percent | VPC* of the sociodemographic strata, corrected | B.3 | `hub/derived.py (SI-2c)` | two_level |
| `<o>.d.flag_n` | count | Strata flagged high-risk at the threshold | ESS 2.3.2 Q6; B.4 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.flag_share_individuals` | percent | Share of individuals in the strata flagged high-risk | ESS 2.3.2 Q6 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.flag_share_cases` | percent | Share of cases in the strata flagged high-risk (equal to the sensitivity) | ESS 2.3.2 Q6 | `hub/build_results.py` | two_level, areas, strata |
| `<o>.bm.value` | percent | Benchmark (target) share of the analysed case, met at or below it (spec outcomes[].benchmark.value) | spec | `hub/build_results.py` | two_level, areas, strata |
| `<o>.bm.published` | percent | The benchmark as stated for the published direction, before its conversion to the analysed case (100 minus bm.value) | spec | `hub/build_results.py` | two_level, areas, strata |
| `<o>.bm.source` | text | Source of the benchmark, in words (spec outcomes[].benchmark.source) | spec | `hub/build_results.py` | two_level, areas, strata |
| `<o>.bm.diff` | points | Overall share minus the benchmark (negative or zero: met) | spec; ESS 2.3.2 Q1 | `hub/build_results.py` | two_level, areas, strata |
| `<o>.bm.diff_abs` | points | Absolute difference of the overall share and the benchmark | spec; ESS 2.3.2 Q1 | `hub/build_results.py` | two_level, areas, strata |
| `<o>.bm.met` | flag | The overall share is at or below the benchmark | spec; ESS 2.3.2 Q1 | `hub/build_results.py` | two_level, areas, strata |
| `<o>.bm.areas_crude_met` | count | Areas whose crude share is at or below the benchmark | spec; ESS 2.3.2 Q1 | `hub/build_results.py` | two_level |
| `<o>.bm.areas_ear_met` | count | Areas whose EAR is at or below the benchmark | spec; ESS 2.3.2 Q1 | `hub/build_results.py` | two_level |
| `<o>.bm.strata_met` | count | A-SD strata whose share is at or below the benchmark | spec; ESS 2.3.2 Q1 | `hub/build_results.py` | two_level, areas, strata |
| `<o>.d.sens` | percent | Sensitivity | ESS Table 6 Q6; B.4 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.spec` | percent | Specificity | ESS Table 6 Q6; B.4 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.ppv` | percent | Positive predictive value | ESS Table 6 Q6 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.FN` | count | False negatives | ESS 2.3.2 Q6 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.FP` | count | False positives | ESS 2.3.2 Q6 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.TP` | count | True positives | ESS 2.3.2 Q6 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.TN` | count | True negatives | ESS 2.3.2 Q6 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.FN_share` | percent | False negatives as a share of all cases (cases outside the high-risk strata) | ESS Table 6 Q6 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.d.FP_share` | percent | False positives as a share of all non-cases | ESS Table 6 Q6 | `hub/derived.py (SI-2c)` | two_level, areas, strata |
| `<o>.t1.pct.<dim>.<k>` | percent | Share of individuals in category k of the dimension (ESS Table 1, all areas) | ESS Table 1 | `hub/build_results.py` | two_level, strata |
| `<o>.n_group_areas` | count | Areas in the colour group of the spec (area.group) | spec | `hub/build_results.py` | two_level |
| `<o>.tA.total` | count | Individuals of the stratum-period file, reported cells (equals N) | data report | `hub/build_results.py` | two_level, areas |
| `<o>.series.n_periods` | count | Periods of the national series | data report | `hub/build_results.py` | two_level, areas, strata |
| `<o>.series.min` | percent | Lowest national share of cases in a period, complete case | data report | `hub/build_results.py` | two_level, areas, strata |
| `<o>.series.max` | percent | Highest national share of cases in a period, complete case | data report | `hub/build_results.py` | two_level, areas, strata |
| `<o>.sens.<v>.est.<m>` | percent | The measure in the version, at full precision; with its interval for a weighted version | SI-3 | `hub/sensitivity.py (SI-3)` | by measure (see the rules) |
| `<o>.sens.<v>.change.<m>` | points | The printed value of the measure in the version minus that of the main analysis (percent to 2 decimals, decomposition to 1) | SI-3 | `hub/sensitivity.py (SI-3)` | by measure (see the rules) |
| `<o>.sens.<v>.N` | count | Individuals in the version | SI-3 | `hub/sensitivity.py (SI-3)` | two_level, areas, strata |
| `<o>.sens.<v>.K` | count | Occupied cells in the version | SI-3 | `hub/sensitivity.py (SI-3)` | two_level, areas, strata |
| `<o>.sens.<v>.max_change` | points | Largest absolute change of a measure in the version | SI-3 | `hub/build_results.py` | two_level, areas, strata |
| `<o>.sens.<v>.max_change_measure` | text | The measure with that change | SI-3 | `hub/build_results.py` | two_level, areas, strata |
| `<o>.sens.max_change` | points | Largest absolute change of any measure in any version | SI-3 | `hub/build_results.py` | two_level, areas, strata |
| `<o>.sens.max_change_version` | text | The version with that change | SI-3 | `hub/build_results.py` | two_level, areas, strata |
| `<o>.sens.max_change_measure` | text | The measure with that change | SI-3 | `hub/build_results.py` | two_level, areas, strata |
| `R.all_agree_8dp` | flag | Python and R agree to 8 decimals on every point estimate of every outcome | SI-4c | `hub/r_twin/compare.py (SI-4c)` | two_level, areas, strata |
| `R.max_interval_limit_diff` | points | Largest difference between the interval limits of Python and R (different random streams) | SI-4c | `hub/r_twin/compare.py (SI-4c)` | two_level, areas, strata |
| `<o>.R.n_compared` | count | Point estimates compared between Python and R | SI-4c | `hub/r_twin/compare.py (SI-4c)` | two_level, areas, strata |
| `<o>.R.max_abs_diff` | difference | Largest absolute difference between Python and R over the point estimates | SI-4c | `hub/r_twin/compare.py (SI-4c)` | two_level, areas, strata |
| `<o>.cluster.CCI` | percent | CCI, standardised and corrected, with the interval of the cluster bootstrap (areas resampled); for comparison only, the assumption the method declines | SI-5; B.6 | `hub/bootstrap_compare.py (SI-5)` | two_level |
| `<o>.boot.shift_VPC_ASD_c` | points | Mean of the within-context replicates minus the estimate, VPC* of the strata (the dose of binomial noise that the recentring removes) | SI-5; B.6 | `hub/bootstrap_compare.py (SI-5)` | two_level, areas, strata |
| `<o>.re.<ctx>.tau2` | variance | Random-effects MAIHDA: between-context variance on the logit scale (contexts: the strata or the areas) | S4 Text; B.5 | `hub/re_compare.R (SI-4b)` | by context (see the rules) |
| `<o>.re.<ctx>.icc_latent` | percent | Random-effects MAIHDA: VPC on the latent scale | S4 Text; B.5 | `hub/re_compare.R (SI-4b)` | by context (see the rules) |
| `<o>.re.<ctx>.icc_band` | text | Band of the latent VPC by ESS Table 5 | ESS Table 5 | `hub/build_results.py` | by context (see the rules) |
| `<o>.re.<ctx>.mor` | ratio | Median odds ratio | S4 Text | `hub/re_compare.R (SI-4b)` | by context (see the rules) |
| `<o>.re.<ctx>.VPC_re` | percent | Random-effects VPC on the probability scale, by simulation (Goldstein, Browne and Rasbash 2002, method B) | S4 Text | `hub/re_compare.R (SI-4b)` | by context (see the rules) |
| `<o>.re.<ctx>.AUC_sm` | percent | CoAUC of the simple-means predictions | S4 Text | `hub/re_compare.R (SI-4b)` | by context (see the rules) |
| `<o>.re.<ctx>.AUC_re` | percent | CoAUC of the shrunken random-effects predictions | S4 Text | `hub/re_compare.R (SI-4b)` | by context (see the rules) |
| `<o>.re.<ctx>.compress` | percent | Range of the random-effects predictions as a share of the range of the simple-means proportions | S4 Text | `hub/re_compare.R (SI-4b)` | by context (see the rules) |
| `<o>.re.<ctx>.atten_mean` | points | Mean absolute attenuation of a context, simple means minus random effects | S4 Text | `hub/re_compare.R (SI-4b)` | by context (see the rules) |
| `<o>.re.<ctx>.atten_max` | points | Largest absolute attenuation | S4 Text | `hub/re_compare.R (SI-4b)` | by context (see the rules) |
| `<o>.re.<ctx>.atten_max_n` | count | Size of the context with the largest attenuation | S4 Text | `hub/re_compare.R (SI-4b)` | by context (see the rules) |
| `<o>.re.<ctx>.K` | count | Contexts in the comparison | S4 Text | `hub/re_compare.R (SI-4b)` | by context (see the rules) |
| `<o>.re.<ctx>.<s>.min` | percent | Lowest prediction of a context (sm: simple means, re: random effects) | S4 Text | `hub/build_results.py` | by context (see the rules) |
| `<o>.re.<ctx>.<s>.max` | percent | Highest prediction of a context | S4 Text | `hub/build_results.py` | by context (see the rules) |
| `<o>.re.<ctx>.<s>.range` | points | Highest minus lowest prediction | S4 Text | `hub/build_results.py` | by context (see the rules) |
| `<o>.re.<ctx>.<s>.sd` | points | Standard deviation of the predictions over the contexts (n - 1, as sd() of R) | S4 Text | `hub/build_results.py` | by context (see the rules) |
| `<o>.re.<ctx>.<s>.flag` | count | Contexts at or above the threshold (the crude overall share) | S4 Text | `hub/build_results.py` | by context (see the rules) |
| `<o>.re.<ctx>.<s>.sens` | percent | Sensitivity of the classification by the predictions | S4 Text | `hub/build_results.py` | by context (see the rules) |
| `<o>.re.<ctx>.<s>.spec` | percent | Specificity | S4 Text | `hub/build_results.py` | by context (see the rules) |
| `<o>.re.<ctx>.<s>.ppv` | percent | Positive predictive value | S4 Text | `hub/build_results.py` | by context (see the rules) |
| `<o>.re.<ctx>.<s>.FN` | count | False negatives, individuals | S4 Text | `hub/build_results.py` | by context (see the rules) |
| `<o>.re.<ctx>.same_classification` | flag | Simple means and random effects classify the same individuals | S4 Text | `hub/build_results.py` | by context (see the rules) |
| `<o>.re.<ctx>.absdiff_mean` | points | Mean absolute difference of the predictions of a context | S4 Text | `hub/build_results.py` | by context (see the rules) |
| `<o>.re.<ctx>.absdiff_max` | points | Largest absolute difference of the predictions of a context | S4 Text | `hub/build_results.py` | by context (see the rules) |
| `<o>.re.<ctx>.cls_maxdiff` | points | Largest difference in sensitivity, specificity or PPV | S4 Text | `hub/build_results.py` | by context (see the rules) |
| `<o>.re.<ctx>.auc_diff` | points | Absolute difference of the two coAUC | S4 Text | `hub/build_results.py` | by context (see the rules) |
| `<o>.re.VPC_re_minus_VPCstar` | points | Random-effects VPC of the strata minus VPC* of the strata (corrected) | S4 Text | `hub/build_results.py` | two_level, areas, strata |
| `re.auc_diff_max` | points | Largest auc_diff of the strata over the outcomes | S4 Text | `hub/build_results.py` | two_level, areas, strata |
| `re.cls_diff_max` | points | Largest cls_maxdiff of the strata over the outcomes | S4 Text | `hub/build_results.py` | two_level, areas, strata |
| `sd.labels` | json | Label of every sociodemographic stratum by its id, from the display labels of the spec | spec | `hub/build_results.py` | two_level, strata |
| `sd.words` | json | Words of every sociodemographic stratum by its id, from the text of the categories of the spec | spec | `hub/build_results.py` | two_level, strata |
| `examples.areas` | text | The example areas of Figure 2 and Table 3 (spec figures.examples) | spec; ESS Figure 2, Table 3 | `hub/build_results.py` | two_level |

## Arrays

An array value is written `{arrays.<array>[<selection>].<field>|spec}`, for example `{arrays.areas.fv[cntry=AB].p|ci1%}` or `{arrays.table1.fv[area=0].pct.sex.2|1}`. The selection names one row (`field=value`, several joined by `;`). Fractions are written in percent by the number specs. A text of the spec is written `{spec.<path>|t}`, for example `{spec.sociodemographic.1.categories.0.display|t}`.

| Array | Selection | Fields | Definition | Program |
|---|---|---|---|---|
| `areas.<o>` | `cntry` | area_name, n, cases, p, p_lo, p_hi, EAR, gap, ARD, K, K_std, gamma_mean, gammaprime_mean, group | One row per area: crude share with its Wilson interval, EAR (p*area, the plain mean of its strata with n >= minn), composition gap (EAR minus crude share), area ARD*, occupied strata and those with n >= minn, mean modification component, group flag of the spec | `hub/derived.py (SI-2c)` |
| `sd.<o>` | `sd` | label, n, cases, p, p_lo, p_hi, delta, deltaprime, n_areas, n_std, n_Delta_neg, n_Delta_pos, n_Delta_neg_large, n_Delta_pos_large, n_large, gamma_msq, gamma_sig, floor_cells | One row per sociodemographic stratum: pooled share with its Wilson interval (every stratum), shared stratum ARD component (delta, over the strata with n >= minn), the areas that hold it and those with n >= minn, counts of the stratum ARDs by sign, mean squared modification component, modifications beyond 1.96 SE, floor cells | `hub/derived.py (SI-2c)` |
| `cells.<o>` | `cntry;sd` | area_name, area, n, cases, p, p_lo, p_hi, EAR, crude, Delta, d, delta, gamma, gamma_se, gamma_sig, expected, floor, gammaprime, dev_std_sig, dev_crude_sig, dev_std_wald, dev_crude_wald, reading, below_minn | One row per occupied area-sociodemographic stratum: share with its Wilson interval, the area EAR and crude share, stratum ARD (Delta) and deviation from the crude share (d), shared component (delta), modification component (gamma) with its standard error and the flag beyond 1.96 SE, expected share (EAR plus delta) and the floor flag, the reading of ESS Table 3. For a stratum with n < settings.minn (below_minn true) the fields of the size-standardised decomposition (Delta, gamma, gamma_se, gamma_sig, expected, floor, gammaprime, dev_std_sig, dev_std_wald, reading) are null, as in the engine | `hub/derived.py (SI-2c)` |
| `top_modifications.<o>` | `cntry;sd` | gamma, se, n, area_name | The most evident modifications (rule D5 of hub/derived.py) | `hub/derived.py (SI-2c)` |
| `examples.<o>.fig2.cells` | `cntry` | the fields of cells, and pstar, ARD, tick, dist_tick | The example areas of Figure 2 in the stratum with the largest shared component (examples.<o>.fig2.sd) | `hub/build_results.py` |
| `examples.<o>.table3.cells` | `cntry` | the fields of cells, and pstar, ARD, tick, dist_tick | The example areas of Table 3 in the stratum with the lowest shared component (examples.<o>.table3.sd) | `hub/build_results.py` |
| `table1.<o>` | `area (0 for all {Ap})` | cntry, area_name, group, N, cases, pct.<dim>.<k>, pct_cases | Table 1: individuals, the percentage in each category of each dimension (<k> its position, from 1) and the share of cases | `hub/build_results.py` |
| `tableA.<o>` | `area` | area_name, periods.<period>.n, periods.<period>.cases, periods.<period>.share, periods.<period>.unreported, periods.<period>.masked, periods.<period>.left_out (with exclude_area_periods), total, total_cases, total_share | Table A: individuals, cases and the share of cases analysed by area and period, whether the area-period was reported or left out on the user's decision, and the number of masked cells | `hub/build_results.py` |
| `left_out` | `area;period` | area_name, index | The area-periods left out on the user's decision, with the index of their entry in exclude_area_periods of the spec (present only with exclude_area_periods) | `hub/build_results.py` |
| `breaks` | `index` | period, areas | The known breaks in the reporting (source.breaks of the spec): the first period and the areas, all or a list of labels; the event and its source are texts of the spec (present only with source.breaks) | `hub/build_results.py` |
| `series.<o>` | `period` | n, cases, share, n_published, share_published | The series by period: individuals and cases analysed and published (built by the hub where build.margins is strata or records), with their shares | `hub/build_results.py` |
| `flags.<o>` | `area;period` | area_name, ratio, direction | The anomaly flags of the data report: the area-period, its share of the national total of the period against the median share of the area (ratio), and the direction (reported, not acted on) | `hub/build_results.py` |
| `sensitivity` | `outcome;tag` | version, kind, N, K, and the measures prevalence, VPC_ASD_crude, CCI_crude, VPC_ASD_std_uncorr, VPC_ASD_std_corr, VPC_A_std_corr, CCI_std_corr, AUC, AUC_area, AUC_s, AUC_area_ear, decomp_CCI, decomp_G, decomp_CMI | The sensitivity analyses as printed (percent to 2 decimals, decomposition to 1); H1 is the main analysis | `hub/sensitivity.py (SI-3)` |
| `bootstrap` | `outcome;key` | measure, estimate, within_recentred_lo, within_recentred_hi, shift, within_raw_lo, within_raw_hi, cluster_lo, cluster_hi | The comparison of intervals of SI-5 (level publication), as printed | `hub/bootstrap_compare.py (SI-5)` |
| `re.<o>.<ctx>` | `lab` | n, p_sm, p_re | Simple-means and random-effects predictions of each context (level publication) | `hub/re_compare.R (SI-4b)` |

## Formats by unit

| Unit | Specs |
|---|---|
| percent | 0-4, 0%-4%, +0-+4, +1%, +2%; ci and CI where an interval is stored |
| points | 0-4, +0-+4 |
| count | n, 0 |
| flag | n (1 yes, 0 no) |
| text | t |
| period | period, t |
| periods | aplist, t |
| date | date, t |
| stratum | stratum, stratumlab, n |
| ratio | 0-4 |
| correlation | 0-4 |
| variance | 0-4 |
| x100 | 0-4 |
| json | (not written in text; read by the programs) |
| difference | 0-4 (or scientific notation in the analysis log) |

## Specs

The specs of `hub/keys.py`: `n`, `0`, `1`, `2`, `3`, `4`, `0%`, `1%`, `2%`, `3%`, `4%`, `+0`, `+1`, `+2`, `+3`, `+4`, `+1%`, `+2%`, `ci0`, `ci1`, `ci2`, `ci1%`, `ci2%`, `CI1%`, `CI2%`, `t`, `period`, `date`, `stratum`, `stratumlab`, `aplist`.
