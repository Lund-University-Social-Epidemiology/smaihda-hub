# Data. The stratum table

`ESS_tabla_estratos_n_casos.csv` has one row per country-sociodemographic (C-SD) stratum and outcome, 384 strata by 3 outcomes, 1,152 rows. It comes from the five integrated files of the European Social Survey, rounds 7 to 11, with the selection of Section 2.1 of the article and SI-A and the variables of Section 2.2. Every program of the supplementary information reads this table, except the check SI-3b, which reads the original ESS records.

| Column | Content |
|---|---|
| `area` | Country, 1 to 24, in the alphabetical order of `cntry` |
| `cntry` | Country, two-letter code as in the ESS files |
| `strata_sociodem_id` | Sociodemographic stratum, 1 to 16, equal to (sex − 1) × 8 + (age4 − 1) × 2 + inc2 |
| `strata_global_id` | C-SD stratum, equal to area × 100 + strata_sociodem_id |
| `eu15` | 1 for the EU-15 countries, 0 for the post-2004 accession states |
| `sex` | 1 men, 2 women |
| `age4` | Age group: 1 is 15-29, 2 is 30-44, 3 is 45-59, 4 is 60 and over |
| `inc2` | Financial situation of the household: 1 no difficulty (living comfortably or coping on present income), 2 difficulty (finding it difficult or very difficult) |
| `outcome` | `salud_mala`, poor or very poor self-rated health; `salud_regular_mala`, fair, poor or very poor self-rated health; `limitacion`, activity limitation, a lot or to some extent |
| `n` | Number of individuals with information on the outcome |
| `cases` | Number of individuals with the outcome |
| `w_post_sum`, `w_post_cases` | Sum of the post-stratification weight and weighted number of individuals with the outcome. The weight is anweight divided by its mean within country and round, among the individuals with information on the outcome |
| `w_anweight_sum`, `w_anweight_cases` | The same for the analysis weight, anweight, as released by the ESS |
| `w_post_noncases`, `w_post_sq_cases`, `w_post_sq_noncases` | Sum of the post-stratification weight over the individuals without the outcome, and sums of the squared weight over the individuals with and without the outcome. With the two columns above they give the effective size of the weighted proportion of the stratum by linearisation, p(1 − p) / Var(p), with Var(p) = [(1 − p)² × sum of squared weights with the outcome + p² × sum of squared weights without it] / (sum of weights)², which sets its binomial noise (smaihda v1.10.0) |
| `w_anweight_noncases`, `w_anweight_sq_cases`, `w_anweight_sq_noncases` | The same for anweight |

The weight columns are used only by the weighted sensitivity analysis (SI-3). The six columns of the non-cases and of the squared weights were added on 16 October 2026; every other column is unchanged. The activity-limitation rows sum to 170,823 individuals, because that item has 370 more missing values than the other two.

## The program that builds the table

`SI-7_build_stratum_table.py` builds `ESS_tabla_estratos_n_casos.csv` from the five ESS integrated files, with the selection of Section 2.1 of the article and SI-A and the variables of Section 2.2, and prints the flow of Figure 1. The original ESS records are not published. Anyone can download them free of charge from the ESS Data Portal (ess.sikt.no), in the editions and with the digital object identifiers listed in SI-A (A7). Run it with the folder that holds the downloaded files:

    python SI-7_build_stratum_table.py <folder with the ESS files> [--individual] [--out <folder>]

With `--individual` it also writes `dataset-ess-individual.csv`, one row per respondent, next to the ESS files. That file is the input of the check SI-3b and is not published. Run on the editions of SI-A, the program reproduces the published table byte for byte.


**PLOS version (29-10-2026).** The stratum table itself, `ESS_tabla_estratos_n_casos.csv`, is not redistributed with the article, because the ESS data are licensed CC BY-NC-SA 4.0. Build it from the five ESS integrated files with `SI-7_build_stratum_table.py`; every other program of this file then runs on it.
