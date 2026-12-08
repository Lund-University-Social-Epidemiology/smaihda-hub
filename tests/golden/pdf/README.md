# Golden case: tables of published articles (PDF)

The route from a table printed in a published article to the long CSV of the hub (`hub/pdf_table.py`, v1.5.0), and
the designs with one grouping run on it. The two articles are open access under CC BY 4.0 and are kept unchanged in
`input/` (`tests/golden/LICENSES.md`). Only the printed tables are read: nothing from the data behind the articles
enters the hub (task of v1.5.0, the data gate).

| Input | Article | Table | Grouping | Total |
|---|---|---|---|---|
| `input/bmjopen-2022-063117.pdf` | Merlo J, Öberg J, et al. BMJ Open 2023;13:e063117, doi:10.1136/bmjopen-2022-063117 | Table 2, page 7 | 21 regions | the row Sweden |
| | | Table 3, page 9 | 24 strata: sex (group rows), age, income, country of birth | the row Sweden |
| `input/s12913-025-13335-y.pdf` | Öberg J, et al. BMC Health Serv Res 2025;25:1144, doi:10.1186/s12913-025-13335-y | Table 5, page 8, left column | 21 regions | Table 4 (page 7): the row Total and its heading |
| | | Table 6, page 10 | 36 strata: sex (group rows), age, income, country of birth | as Table 5 |

The table profiles are the approved profiles `bmj_table2`, `bmj_table3`, `bmc_table5` and `bmc_table6` of
`profiles/tables/`, each with the SHA-256 of its PDF, which the specifications name by name. In both articles
n is the number of cases and N the number of individuals. The separator of thousands is a space in the BMJ tables and
in BMC Table 5, a comma in BMC Table 6 and in the heading of BMC Table 4; numbers of four digits have none.

The specifications of the four analyses are in `specs/`, one per table. The BMJ tables count the patients who used statins, where a higher share is better, so their analysed case is the complement, the patients who did not (`case_from: complement`, decision D15 of v1.5.0); the BMC tables count the individuals with potentially inappropriate medication, the unfavourable case as published. A specification names its files in a work folder that holds the PDF in `input/` and the CSV and record of the extraction.

`test_extract.py` checks the four tables against their printed percentages and totals, with planted errors (a changed
digit, a missing row, a row from the wrong table, a decimal comma, the separator of thousands, a stratum twice or
missing, a CSV changed after the extraction, a changed PDF, a name not among the approved profiles, an approved
profile with the PDF of the other article). `test_auc.py` runs the four analyses with one grouping and
compares the coAUC of each grouping with the AUC that the article prints on the table's own line for the model with that
grouping alone; the reference is the printed string, read from the text layer, and no number is typed.

Observations about the sources, recorded and not corrected: the running text of BMJ (page 6) gives 29 231/35 044 where
Tables 2 and 3 give 29 321/35 044; BMJ Table 3 prints three intervals whose limits equal the point estimate (the route
reads no interval); BMJ's text gives 0.608 for the full model where its tables give 0.618.
