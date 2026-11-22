# Data

The data files of the repository, their sources and licences are listed in `LICENSES.md`.

## The ESS stratum table

The golden ESS test needs the stratum table of the ESS application of S-MAIHDA (Merlo J, Öberg J, Rodriguez-Lopez M, Perez-Vicente R. Inequalities in self-rated health across European Union countries: a Simple-Means MAIHDA demonstration using the European Social Survey. Version 2. medRxiv. 2026. doi:10.64898/2026.10.20.26366006). The table is not distributed: it is derived from ESS data, which are licensed under CC BY-NC-SA 4.0, and the ESS authors did not publish it.

To rebuild it:

1. Download the ESS integrated files of rounds 7 to 11 from the ESS Data Portal (https://ess.sikt.no), under the ESS conditions of use. The editions are listed in S1 Text of the ESS preprint.
2. Run `third_party/ess_si/SI-7_Data/SI-7_build_stratum_table.py` as its `README.md` describes. It writes `ESS_tabla_estratos_n_casos.csv`.
3. Give its path to the tests with the environment variable `SMAIHDA_ESS_TABLE`. The golden ESS test checks the SHA-256 of the table before it runs.

Keep the table outside the repository. `.gitignore` excludes its name.
