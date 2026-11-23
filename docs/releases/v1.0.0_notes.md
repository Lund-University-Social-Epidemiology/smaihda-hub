First release of smaihda-hub, the pipeline that runs Simple-Means MAIHDA with smaihda on published aggregated statistics and open survey microdata, and delivers a locked results file, a full analysis report and a two-page report sheet.

Engine: smaihda v1.10.0, commit 1ec2dc474f74bae9e6f8060f2b075ee85328a6a8, doi:10.5281/zenodo.24404839, pinned as the submodule engine/. The engine repository is public, so the submodule is fetched without a credential.

Tests (TEST_REPORT.md, produced from commit 4bb97bb with a clean working tree and the ESS stratum table supplied; 18 of 18 passed):
- Golden VT, from the raw extract of 17 September 2026 (every simple-means value compared with ==; the values of the glmer fits of the random-effects comparison pass when identical at the printed precision and within a relative difference of 1e-5, since the optimiser stops at a convergence tolerance): the build (47 checks), the engine, the R twin and the derived quantities, exact, with Python and R agreeing to 8 decimals (31), the masking handlings H2 to H6 (21), and the locked results against VT_results_locked.json v1.9.1 (32).
- Golden ESS, with the ESS stratum table supplied: the programs SI-2, SI-4, SI-4b and SI-5 of the ESS supplement reproduce the 5 published outputs line by line with the pinned engine; the derived measures reproduce 115 of 115 numbers of the ESS preprint text; the weighted versions reproduce the published SI-3 output (9 checks).
- Golden Malmö: the R output of S6 Text and the numbers of the text of the S-MAIHDA preprint, and the report sheet with every label inside its column and the page (16 checks).
- S8 toy spreadsheet: every measure, variance and cell value computed by formula, within 1e-9 (47 checks).
- Strata below settings.minn: a hand-computed case with exact fractions, every value within 1e-9, the identities with the engine, the figures and the full report by the rule, minn = 1, and the two stops with their questions (24 checks).
- Engine version: the golden VT and Malmö cases give the same estimates and printed lines under smaihda v1.9.0 and v1.10.0, in Python and R (estimates compared with a tolerance of 1e-9, printed lines word by word).
- Known and second structure, synthetic data with tolerances set before the run, with a benchmark stated for the analysed case and one stated for the published direction (32 checks).
- Stress case beyond the tested ranges (60 areas, 24 strata, 3 outcomes), once with strata from 10 individuals and once from 8, below minn: every check of the reports passed, the labels of the report sheet included (6 checks).
- Scope of v1.0.0: the refusals and warnings with their questions, and the validation of the benchmark at locking (19 checks).
- Wording: the full report, the report sheet and the data report, rendered with the words of every spec of the tests and of two more sets (words beginning with a vowel, case words naming a person, irregular plurals, labels of two words), hold no article before a word of the spec, no hyphen that joins a word of more than one word and none of the constructions that depend on what a word names, and the 40 rendered report sheets keep every label and every word of their text inside its column (48 checks).
- Planted errors: 46 checks, 32 planted errors caught, the swapped numbers warned, 13 clean controls passed.
- Without Claude: the README command on the golden VT spec passes every check and gives the locked results of the golden test, and its reports print the random-effects values at the precision the golden test applies (5 checks).
The comparisons of hub Tables 1, 3b, A1, A2 and 6 and Figure 3b with the VT tables and figure were one-off comparisons during the build and are not repeated by the tests.

Untested or left out: the weighting path is tested only where the ESS stratum table is supplied, not in GitHub Actions; SI-3b (bootstrap of individual records) is not part of v1.0.0. The Stata validation kit (hub/stata_kit.py) was generated and its expected values checked against the VT do-file, but it was not run in Stata; the VT results it would check are identical to those validated in Stata on 2026-10-20. The patient-chosen sensitivity analysis of the waiting-time study is out of scope.

How to cite: smaihda-hub through CITATION.cff. The engine with Merlo J, Bashir NZ, Rodriguez-Lopez M, Khalaf K, Öberg J, Perez-Vicente R. Describing health inequalities without distortion: Simple-Means MAIHDA vs Random-Effects MAIHDA. Version 2. medRxiv. 2026. doi:10.64898/2026.08.17.26360592, and the DOI of the version used, doi:10.5281/zenodo.24404839.

Licence: MIT for the code, CC BY 4.0 for the README and docs/; files under data/ and third_party/ carry the licences given in their LICENSES.md.
