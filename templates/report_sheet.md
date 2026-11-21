# Notes on the report sheet

`hub/report_sheet.py` writes the two-page report sheet from the locked results file. Nothing on it is written by hand.

Page 1. The bands of ESS Table 5 with the coAUC* (general contextual effect) and the coAUC (discriminatory accuracy) of every outcome, the area alone beside each, and Figure 3a of each outcome side by side on a common axis, with the benchmark of an outcome, where the spec gives one, as a solid line beside the dashed overall share. One column per outcome, at most 3; more outcomes give one sheet per group of 3. The label column of each panel is widened to its widest label and long stratum labels wrap, so that no label is clipped.

Page 2. The six questions of the ESS preprint with a one-sentence answer per outcome and the measure behind it, then the data, the method and a provenance line.

Wording rules (in code, `Sheet.q1()` to `Sheet.q6()`):
- The terms coAUC* and coAUC throughout, as in the full report, never "contextual AUC" (Johan, 2026-11-20). "Shared" for the shared stratum ARD component, "overall share" for the crude share of the outcome over all areas.
- Q3 and Q5 state the band of Table 5; when the strata and the area alone fall in the same band, one band is named.
- Q4 names the largest of CCI, G and CMI, then the other two.
- Q2 names the stratum with the largest mean squared stratum ARD modification component.
- Every word of the design comes from the spec: the unit, the case words, the area label, the dimensions, the categories, the title, the definition of a case and the note on the data.

Check: `python -m hub.check_report --results <ID>_results_locked.json --spec <ID>_spec.yaml --sheet <ID>_report_sheet.html --keys <ID>_report_sheet_keys.csv`. It checks every key, every plotted mark (value and position), the benchmark line against the spec, the axis labels and band limits, every number token, number words and style. With the PDF tools, `run_analysis.py` also checks in Chromium that every label lies inside its column and the page (`check_sheet_layout()`). It must give 0 failures.
