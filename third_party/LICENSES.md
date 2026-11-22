# Third-party material: source, licence and attribution

The files under `third_party/` were published by others under CC BY 4.0 and are used unchanged, as test references and, for `compare_re()`, as a program that the hub calls. They are not covered by the MIT licence of the hub's code. The SHA-256 of each file is in `MANIFEST.sha256`. The hub's own computations never use the files of `smaihda_s6/` and `smaihda_s8/`: they are references for tests only.

## `ess_si/`

Source: S1 File (folders SI-1 to SI-7) of Merlo J, Öberg J, Rodriguez-Lopez M, Perez-Vicente R. Inequalities in self-rated health across European Union countries: a Simple-Means MAIHDA demonstration using the European Social Survey. Version 2. medRxiv. 2026. doi:10.64898/2026.10.20.26366006.

Licence: CC BY 4.0, with attribution to the authors and the preprint.

Content, in the folder layout of S1 File: the analysis programs of the ESS application and their published outputs (SI-1, SI-2, SI-3, SI-4, SI-5), the figure programs (SI-6, without `fig1_flow.py`, whose counts are typed in the program) and the program that builds the stratum table from the ESS files (SI-7). The engine files of S1 File are not copied: the hub takes them from the `smaihda` submodule (`engine/`, v1.10.0). Not included: `SI-3b_individual_bootstrap.py` and its outputs, which need the individual records. `SI-4_R/SI-4b_compare_re_R.R` (the function `compare_re()`) is called by the hub's random-effects comparison.

## `smaihda_s6/`

Source: Merlo J, Bashir NZ, Rodriguez-Lopez M, Khalaf K, Öberg J, Perez-Vicente R. Describing health inequalities without distortion: Simple-Means MAIHDA vs Random-Effects MAIHDA. Version 2. medRxiv. 2026. doi:10.64898/2026.08.17.26360592.

Licence: CC BY 4.0, with attribution to the authors and the preprint.

| File | From | Use |
|---|---|---|
| `text_numbers_decomposition.py`, `README.md` | S6 File, unchanged | Check of the hub's derived measures on the Malmö table |
| `S6_Text_R_output_Malmo.txt` | S6 Text: the output of the R program on the Malmö table (B = 2000, seed 2026), copied as text from the document without change, with a final newline | Reference of the golden Malmö test |

## `smaihda_s8/`

Source: S8 File of the S-MAIHDA preprint (reference as above), renamed from `media-15.xlsx` to `S8_File_toy_example.xlsx`, content unchanged.

Licence: CC BY 4.0, with attribution to the authors and the preprint.

Use: a toy example with every measure computed by spreadsheet formula and a check cell for each identity, used as a hand-computed test.
