# Golden case: the ESS application

**Source.** S1 File of Merlo J, Öberg J, Rodriguez-Lopez M, Perez-Vicente R. Inequalities in self-rated health across European Union countries: a Simple-Means MAIHDA demonstration using the European Social Survey. Version 2. medRxiv. 2026. doi:10.64898/2026.10.20.26366006, CC BY 4.0, with attribution to the authors and the preprint (`tests/golden/LICENSES.md`). `reference/` keeps the folder layout of S1 File: the programs and published outputs of SI-2 (Python), SI-3 (weights), SI-4 (R, and SI-4b, the random-effects comparison) and SI-5 (intervals), the labels of the 16 strata (`reference/SI-6_Figures/labels_sd_A.csv`), and SI-7, the program that builds the stratum table. `compare_re()` of SI-4b, which the hub itself calls, is in `hub/third_party/`.

**Input.** The ESS stratum table `ESS_tabla_estratos_n_casos.csv`, which is never part of the repository: it is derived from ESS data licensed under CC BY-NC-SA 4.0, and the ESS authors did not publish it. The tests read it from the path in the environment variable `SMAIHDA_ESS_TABLE` and check its SHA-256. Without it they are skipped and say why. To rebuild it:
1. Download the ESS integrated files of rounds 7 to 11 from the ESS Data Portal (https://ess.sikt.no), under the ESS conditions of use. The editions are listed in S1 Text of the ESS preprint.
2. Run `reference/SI-7_Data/SI-7_build_stratum_table.py` as its `README.md` describes. It writes `ESS_tabla_estratos_n_casos.csv`.
3. Keep the table outside the repository (`.gitignore` excludes its name) and give its path in `SMAIHDA_ESS_TABLE`.

**Specification.** None: the programs of S1 File run as published, and the derived measures run on the table directly.

**What the tests compare.**
- `test_programs.py`: the programs SI-2, SI-4, SI-4b and SI-5, run with the pinned engine, against their published outputs, line by line.
- `test_derived.py`: `hub/derived.py` against the numbers of the text of the ESS preprint, as the preprint rounds them.
- `test_weighted.py`: the weighted versions of the hub against the published output of SI-3.

Run: `SMAIHDA_ESS_TABLE=<path> python tests/golden/ess/test_derived.py`, or all of them with `python3 tests/run_tests.py golden`.
