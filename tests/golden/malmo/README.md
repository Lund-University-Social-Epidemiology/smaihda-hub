# Golden case: Malmö, the application of the S-MAIHDA preprint

**Source.** Merlo J, Bashir NZ, Rodriguez-Lopez M, Khalaf K, Öberg J, Perez-Vicente R. Describing health inequalities without distortion: Simple-Means MAIHDA vs Random-Effects MAIHDA. Version 2. medRxiv. 2026. doi:10.64898/2026.08.17.26360592. The input is the stratum table of S5 File (`input/`); the references are the R output of S6 Text and the program `text_numbers_decomposition.py` of S6 File with its README (`reference/`). All CC BY 4.0, with attribution to the authors and the preprint (`tests/golden/LICENSES.md`).

**Specification.** `spec.yaml`: two outcomes (psychotropic medication, private GP choice), 25 areas, sex by three age groups by two income groups, one period (a cross-section), profile `stratum_table`.

**What the test compares** (`test_malmo.py`):
- the pinned R engine against the output of S6 Text, line by line, the version line aside;
- `text_numbers_decomposition.py`, run unchanged on the table, against the numbers of the text of the preprint;
- the hub run end to end: every check of the run passes, and the locked results give the numbers that `text_numbers_decomposition.py` checks;
- the report sheet as PDF, with every label and line of text inside its column, and the wording of a single period, with a planted error and a clean control.

Run: `python tests/golden/malmo/test_malmo.py [--out <folder>]`.
