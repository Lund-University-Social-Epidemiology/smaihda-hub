# Golden case: the toy example of S8 File

**Source.** S8 File of the S-MAIHDA preprint (Merlo J, Bashir NZ, Rodriguez-Lopez M, Khalaf K, Öberg J, Perez-Vicente R. Describing health inequalities without distortion: Simple-Means MAIHDA vs Random-Effects MAIHDA. Version 2. medRxiv. 2026. doi:10.64898/2026.08.17.26360592), renamed to `input/S8_File_toy_example.xlsx`, content unchanged. CC BY 4.0, with attribution to the authors and the preprint (`tests/golden/LICENSES.md`).

**Specification.** Written by the test from the workbook: three areas by two strata, one outcome, profile `stratum_table`, B = 200.

**What the test compares** (`test_toy.py`): the hub, run end to end, against every measure, variance and cell value that the workbook computes by formula (the values stored when the file was saved, nothing recomputed), within 1e-9, and the check cells of the workbook, which must be 0.

Run: `python tests/golden/s8/test_toy.py [--out <folder>]`.
