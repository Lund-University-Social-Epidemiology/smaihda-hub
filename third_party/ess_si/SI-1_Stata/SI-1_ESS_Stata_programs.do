* ==================================================================
* SI-1 (ESS adaptation). Simple-Means MAIHDA in Stata
* ==================================================================
* The analysis runs with the smaihda command v1.10.0, which is v1.9.0 of the
* S-MAIHDA preprint (S1 File) with one addition, the option weights() for
* survey weights (used only in Step 4), from the published stratum table,
* ESS_tabla_estratos_n_casos.csv (SI\SI-7_Data). The table has one row per
* country-sociodemographic stratum and outcome, with the number of
* individuals (n) and the number with the outcome (cases). The command
* reads it with the option n().
*
* Dataset. European Social Survey rounds 7 to 11 (2014 to 2023), EU-27.
* N = 171,193 individuals aged 15 or more, 24 countries, 16
* sociodemographic strata (sex x age4 x income difficulty), 384 C-SD
* strata, all occupied.
* Outcomes: salud_mala (poor or very poor self-rated health),
* salud_regular_mala (fair, poor or very poor self-rated health) and
* limitacion (hampered by illness or disability; 370 missing values, so
* its rows sum to 170,823 individuals).
*
* Requires: the smaihda command v1.10.0. smaihda.ado and its help file,
* smaihda.sthlp, are shipped in this folder, and Stata finds them here
* when the do-file is run from this folder, SI-1_Stata, with the folder
* SI-7_Data beside it. -which smaihda- must report version 1.10.0.
* ==================================================================

capture log close
clear all
set more off
log using "SI-1_ESS_Stata_programs.log", replace text
which smaihda

* ------------------------------------------------------------------
* Step 1: Read and check the stratum table
* ------------------------------------------------------------------
* Expected: 1,152 rows (384 C-SD strata x 3 outcomes), 24 countries,
* 16 SD strata and 384 C-SD strata. Individuals (n) and cases per outcome:
*   limitacion           n = 170,823   cases = 45,476
*   salud_mala           n = 171,193   cases = 13,256
*   salud_regular_mala   n = 171,193   cases = 59,237

import delimited using "../SI-7_Data/ESS_tabla_estratos_n_casos.csv", clear
count
quietly tab area
display "areas (countries) = " r(r)
quietly tab strata_sociodem_id
display "SD strata = " r(r)
quietly tab strata_global_id
display "C-SD strata = " r(r)
tabstat n cases, by(outcome) statistics(sum) format(%12.0fc)

* ------------------------------------------------------------------
* Step 2: The analysis, one outcome at a time
* ------------------------------------------------------------------
* The number of cases is the outcome variable, and n() gives the number
* of individuals of each row. B = 2000 and seed = 2026, as in the Python
* and R programs (SI-2 and SI-4). The command prints crude proportions
* (STEP 1), EAR-standardised country proportions (STEP 2), Delta_C,SD
* (STEP 4), the within-context bootstrap (STEP 5) and the summary
* statistics with the VPC, CCI, coAUC (with the coAUC*EAR),
* threshold classification and the CCI/G/CMI decomposition (STEP 6).
* No areacovar() is specified: the EU-15 / post-2004 classification is
* descriptive and appears only in the figures.
*
* Expected values. The point estimates are those of the article and of
* the Python and R programs. The interval limits agree with theirs within
* Monte Carlo error, because each program draws its own random numbers.
* The limits below are those of the Python program (SI-2_ESS_output.txt).
*
*   salud_mala (prevalence 7.74%)
*     VPC/ICC_A+SD, crude               9.84%  (9.47 to 10.21)
*     VPC/ICC_A+SD std, corrected      10.40%  (9.68 to 11.20)
*     VPC_A std, corrected              0.93%  (0.78 to 1.14)
*     CCI, std, corrected               8.99%  (7.77 to 10.47)
*     coAUC (C-SD strata)              79.13%  (78.78 to 79.49)
*     coAUC (country level)            60.70%  (60.26 to 61.14)
*     coAUC* (C-SD strata)             80.12%  (79.57 to 80.63)
*     coAUC* (country, size)           61.15%  (60.60 to 61.69)
*     coAUC*EAR (country)              59.72%  (58.94 to 60.60)
*     CCI / G / CMI (%)                  9.0 / 79.9 / 11.1
*
*   salud_regular_mala (prevalence 34.60%)
*     VPC/ICC_A+SD, crude              21.88%  (21.53 to 22.23)
*     VPC/ICC_A+SD std, corrected      22.50%  (21.90 to 23.10)
*     VPC_A std, corrected              3.18%  (2.95 to 3.41)
*     CCI, std, corrected              14.12%  (13.20 to 15.14)
*     coAUC (C-SD strata)              77.68%  (77.46 to 77.89)
*     coAUC (country level)            61.30%  (61.06 to 61.55)
*     coAUC* (C-SD strata)             78.44%  (78.09 to 78.78)
*     coAUC* (country, size)           62.33%  (62.04 to 62.60)
*     coAUC*EAR (country)              60.47%  (60.09 to 60.86)
*     CCI / G / CMI (%)                 14.1 / 78.7 / 7.2
*
*   limitacion (prevalence 26.62%)
*     VPC/ICC_A+SD, crude              14.83%  (14.49 to 15.14)
*     VPC/ICC_A+SD std, corrected      16.96%  (16.27 to 17.66)
*     VPC_A std, corrected              3.90%  (3.61 to 4.20)
*     CCI, std, corrected              22.99%  (21.62 to 24.33)
*     coAUC (C-SD strata)              74.44%  (74.20 to 74.68)
*     coAUC (country level)            60.28%  (60.01 to 60.56)
*     coAUC* (C-SD strata)             76.33%  (75.91 to 76.74)
*     coAUC* (country, size)           60.65%  (60.34 to 60.97)
*     coAUC*EAR (country)              62.62%  (62.13 to 63.12)
*     CCI / G / CMI (%)                 23.0 / 69.3 / 7.7

smaihda cases if outcome == "salud_mala", area(area) ///
    sdstratum(strata_sociodem_id) n(n) bootstrap(2000) seed(2026)

smaihda cases if outcome == "salud_regular_mala", area(area) ///
    sdstratum(strata_sociodem_id) n(n) bootstrap(2000) seed(2026)

smaihda cases if outcome == "limitacion", area(area) ///
    sdstratum(strata_sociodem_id) n(n) bootstrap(2000) seed(2026)

* ------------------------------------------------------------------
* Step 3: Comparison with random-effects MAIHDA (SI-D)
* ------------------------------------------------------------------
* The compare option refits the model with melogit from the same table
* and reports the comparison with the simple means. It takes
* considerably longer than the simple-means analysis.

smaihda cases if outcome == "salud_mala", area(area) ///
    sdstratum(strata_sociodem_id) n(n) bootstrap(2000) seed(2026) compare

smaihda cases if outcome == "salud_regular_mala", area(area) ///
    sdstratum(strata_sociodem_id) n(n) bootstrap(2000) seed(2026) compare

smaihda cases if outcome == "limitacion", area(area) ///
    sdstratum(strata_sociodem_id) n(n) bootstrap(2000) seed(2026) compare

* ------------------------------------------------------------------
* Step 4: Weighted sensitivity analysis (SI-3), option weights() of v1.10.0
* ------------------------------------------------------------------
* The two weights of SI-3: the post-stratification weight normalised within
* country and round (prefix w_post: w_post_sum, w_post_cases, w_post_sq_cases,
* w_post_sq_noncases) and anweight as released (prefix w_anweight). The
* composition of every stratum is its sum of weights, rescaled to N; its
* binomial noise uses the effective size of the weighted proportion by
* linearisation. The point estimates are those of SI-3 (Python); the limits
* agree within Monte Carlo error. Expected, poor or very poor health,
* post-stratification weight: prevalence 7.18%; VPC/ICC std, corrected
* 10.22% (9.47 to 11.10); CCI, std, corrected 9.99% (8.54 to 11.68); coAUC
* 79.67% (79.24 to 80.09); CCI / G / CMI 10.0 / 79.6 / 10.4.

foreach w in w_post w_anweight {
    foreach y in salud_mala salud_regular_mala limitacion {
        smaihda cases if outcome == "`y'", area(area) ///
            sdstratum(strata_sociodem_id) n(n) weights(`w') bootstrap(2000) seed(2026)
    }
}

log close
