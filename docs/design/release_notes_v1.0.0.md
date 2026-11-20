First release of smaihda-hub, the pipeline that runs Simple-Means MAIHDA with smaihda on published aggregated statistics and open survey microdata, and delivers a locked results file, a full analysis report and a two-page report sheet.

Engine: smaihda v1.10.0, commit 1ec2dc474f74bae9e6f8060f2b075ee85328a6a8, doi:10.5281/zenodo.24404839, pinned as the submodule engine/. The engine repository is public, so the submodule is fetched without a credential.

Tests (TEST_REPORT.md): TO FILL, one line per test.

Untested or left out: the weighting path is tested only where the ESS stratum table is supplied, not in GitHub Actions; SI-3b (bootstrap of individual records) is not part of v1.0.0. The Stata validation kit (hub/stata_kit.py) was generated and its expected values checked against the VT do-file, but it was not run in Stata; the VT results it would check are identical to those validated in Stata on 2026-10-20. TO FILL: further items from TEST_REPORT.md.

How to cite: smaihda-hub through CITATION.cff. The engine with Merlo J, Bashir NZ, Rodriguez-Lopez M, Khalaf K, Öberg J, Perez-Vicente R. Describing health inequalities without distortion: Simple-Means MAIHDA vs Random-Effects MAIHDA. Version 2. medRxiv. 2026. doi:10.64898/2026.08.17.26360592, and the DOI of the version used, doi:10.5281/zenodo.24404839.

Licence: MIT for the code, CC BY 4.0 for the README and docs/; files under data/ and third_party/ carry the licences given in their LICENSES.md.
