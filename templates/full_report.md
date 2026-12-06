# Template of the full report

The full report is written by `hub/report_full.py` from the locked results file, with every number as a key `{key|spec}` and the descriptive statements chosen by rules in code. This file records its sections and what fills each. Only the analyst notes are written by hand, with keys, in stage 3.

| Section | Content | Written by |
|---|---|---|
| Analysis summary | ID and level, purpose, source and extract date, legal status and licence, outcomes and their direction, toolkit and engine with commits, the locked specification | `Report.summary()` |
| Data and strata | Per outcome: sample, strata occupied of the grid, periods, checksums, area-periods not reported, masked cells, additivity of the margins, empty strata, strata below minn with the measures that leave them out and those that keep them, strata below small_stratum with where they are not drawn, smallest stratum, the benchmark with its source (and its statement for the published direction), anomaly flags (reported, not acted on) | `Report.data()` |
| Methods | S-MAIHDA and the ESS questions with section references, the terms of Table 2 and Table 4, the classification, the bands of Table 5, the bootstrap, the handling of masked cells | `Report.methods()` |
| Results by question | Questions 1 to 6 of the ESS preprint, a paragraph per outcome; Question 1 compares the benchmark, where given, with the overall share, the areas and the strata | `Report.q1()` to `Report.q6()` |
| Sensitivity analyses | Per outcome, the largest change of a measure of Table 6, overall and per version | `Report.sensitivity()` |
| Checks | Period count, checksums, decomposition and coAUC*EAR, Python against R, random effects and intervals at level publication, the figure check | `Report.checks()` |
| Tables and figures | Tables 1 to 6, Table A, Table B, Table SI-3 and at level publication Tables SI-5 and S1; Figures 1, 2 and 3a, and at level publication 3b, 3c, S1, S2 and S9 | `hub/tables.py`, `hub/figures`, `Report.captions()` |
| Analyst notes | Empty in the template. Claude's own observations, drafted with keys and rendered with `--notes` | stage 3 |
| Provenance | SHA-256 of the specification, the data files and the stratum tables, toolkit and engine with commits and file hashes, environment | `Report.provenance()` |
| References | Not checked | `REFERENCES` |

With one grouping (`design: areas` or `design: strata`, v1.5.0), `ReportOne` of `hub/report_full.py` writes the same sections for the groups: Questions 1, 3, 5 and 6 for the groups, Questions 2 and 4 with the sentence "Not applicable: the source does not report the strata by area.", the tables that apply (Tables 1, 4, 5 and 6, Table A in design areas, Tables B, SI-3, SI-5 and S1) and Figures 1, 3a and S9. An outcome whose analysed case is the complement of the published count says so once, in its definition in the Analysis summary.

## Analyst notes, a passage written with keys

Paragraphs separated by a blank line. Every number as a key. No semicolon, em dash or exclamation mark, no number words, the terms of the ESS preprint. Example:

```
In {tr.d.floor_cells|n} stratum the expected share is negative. Its stratum ARD modification component is partly the floor of the scale.
```

Run `python -m hub.report_full --spec <spec> --out <folder> --notes notes.md`, then `python -m hub.check_report ... --text <ID>_full_report.md --keys <ID>_keys.csv`.
