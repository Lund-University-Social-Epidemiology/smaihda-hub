# Golden cases: source, licence and attribution

Every file under `tests/golden/` carries its own licence, given here by case. The files were published by others, or computed from published data by the waiting-time study, and are used unchanged as inputs and references of the tests. They are not covered by the MIT licence of the hub's code. The SHA-256 of each file is in `MANIFEST.sha256`. No file holds personal data. Each case has a `README.md` that names its source, its licence and what its tests compare.

## `vt/`, the waiting-time study

| File | Source | Licence |
|---|---|---|
| `vt/input/Statistikdatabasen_2026-09-17 14_01_28.xlsx` | Socialstyrelsen, statistical database (Statistikdatabasen), Väntetider till specialiserad vård, extracted 17 September 2026. Name and bytes unchanged | CC0 1.0 (public domain dedication of the statistical database) |
| `vt/reference/VT_results_locked_v1.9.1.json` | Locked results file of the waiting-time study, analysis package v1.9.1 | CC BY 4.0, with attribution to the waiting-time study |
| `vt/reference/SI-2_VT_output.txt` | Printed output of the Python engine, main analysis | as above |
| `vt/reference/SI-2_VT_estimates.json` | Estimates of the main analysis at full precision | as above |
| `vt/reference/SI-4_VT_output.txt` | Printed output of the R engine, main analysis | as above |

In the extract, "X" marks values masked for confidentiality (small cells and cells from which they could be derived) and "--" a region-month with missing data, as Socialstyrelsen confirmed on 6 November 2026. The references are attributed to the waiting-time study (Öberg J, Perez Vicente R, Midlöv P, Merlo J). They are unpublished results until the study is submitted or posted as a preprint, and the repository stays private until then. They were computed from the extract in `vt/input/`.

## `malmo/`, the application of the S-MAIHDA preprint

Source: Merlo J, Bashir NZ, Rodriguez-Lopez M, Khalaf K, Öberg J, Perez-Vicente R. Describing health inequalities without distortion: Simple-Means MAIHDA vs Random-Effects MAIHDA. Version 2. medRxiv. 2026. doi:10.64898/2026.08.17.26360592.

Licence: CC BY 4.0, with attribution to the authors and the preprint.

| File | From | Use |
|---|---|---|
| `malmo/input/dataset-smaihda_stratum_table.csv` | S5 File, unchanged | The input of the case |
| `malmo/reference/text_numbers_decomposition.py`, `malmo/reference/README.md` | S6 File, unchanged | Check of the hub's derived measures on the Malmö table |
| `malmo/reference/S6_Text_R_output_Malmo.txt` | S6 Text: the output of the R program on the Malmö table (B = 2000, seed 2026), copied as text from the document without change, with a final newline | Reference of the golden Malmö test |

## `ess/`, the ESS application

Source: S1 File (folders SI-2 to SI-7) of Merlo J, Öberg J, Rodriguez-Lopez M, Perez-Vicente R. Inequalities in self-rated health across European Union countries: a Simple-Means MAIHDA demonstration using the European Social Survey. Version 2. medRxiv. 2026. doi:10.64898/2026.10.20.26366006.

Licence: CC BY 4.0, with attribution to the authors and the preprint.

Content, in the folder layout of S1 File under `ess/reference/`: the analysis programs of the ESS application and their published outputs (SI-2, SI-3, SI-4, SI-5), the labels of the 16 strata (`ess/reference/SI-6_Figures/labels_sd_A.csv`) and the program that builds the stratum table from the ESS files (SI-7). The engine files of S1 File are not copied: the hub takes them from the `smaihda` submodule (`engine/`). `SI-4b_compare_re_R.R`, which the hub itself calls, is in `hub/third_party/`, and the test of the programs copies it beside `SI-4b_run_RE_ESS.R`. Not included: the Stata programs of SI-1 and the figure programs of SI-6, which no test uses (removed in v1.1.0) and which are public in the supplement, and `SI-3b_individual_bootstrap.py` with its outputs, which need the individual records.

The ESS stratum table (`ESS_tabla_estratos_n_casos.csv`) is never committed, in any form. It is derived from ESS data licensed under CC BY-NC-SA 4.0. `ess/README.md` says how to rebuild it.

## `s8/`, the toy example of the S-MAIHDA preprint

Source: S8 File of the S-MAIHDA preprint (reference as for `malmo/`), renamed from `media-15.xlsx` to `s8/input/S8_File_toy_example.xlsx`, content unchanged.

Licence: CC BY 4.0, with attribution to the authors and the preprint.

## `pdf/`, tables of published articles (v1.5.0)

Two open-access articles, committed unchanged (Johan, decision 2 of the review of round 1 of STOP A of v1.5.0). Only the text layers of the tables named in `pdf/README.md` are read; nothing from the data behind the articles enters the hub. The copy of BMJ Open carries the download stamp of the publisher on each page; the licence statement of the article governs.

| File | Article | Licence | Source | SHA-256 | Changes |
|---|---|---|---|---|---|
| `pdf/input/bmjopen-2022-063117.pdf` | Merlo J, Öberg J, et al. BMJ Open 2023;13:e063117, doi:10.1136/bmjopen-2022-063117 | CC BY 4.0 (Creative Commons Attribution 4.0 Unported, as the article states) | The PDF of the article from bmjopen.bmj.com, as downloaded (`Statins.full.pdf`), renamed | `dabc1a8795cf41e52d27e556f8075ec36e5d275cef4556babbf8900bf1d7fc7c` | unchanged |
| `pdf/input/s12913-025-13335-y.pdf` | Öberg J, et al. BMC Health Serv Res 2025;25:1144, doi:10.1186/s12913-025-13335-y | CC BY 4.0 (Creative Commons Attribution 4.0 International, as the article states) | The PDF of the article from BioMed Central, as downloaded (`Geographic_and_socioeconomic_differences_in_potentially_inappropriate_medication_among_older_adults.pdf`), renamed | `e57bd3943ae8e34ea8f6dbe6b5ead70e75ab788cfd2546ee304fdf777ee1d426` | unchanged |

Third-party material: the map of Fig. 2 of the BMC article is based on the GSD overview map of Lantmäteriet (reference 31 of the article, "Overview Map County Borders 1:250,000"), Lantmäteriet open data under CC0 (Johan, D14 of the plan of v1.5.0). The hub uses only the text layer of Tables 4 to 6 of that article.

The README and the tests of `pdf/`, and the table profiles of these tables, which are in `profiles/tables/` from v1.6.0, are files of the hub (MIT for the code, CC BY 4.0 for the documents).
