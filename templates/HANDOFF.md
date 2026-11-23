# Handoff: <ID>

What a writing project needs from this package, and how to use the keys there.

## The package
- `<ID>_results_locked.json`: the only source of numbers. Every scalar has a key, a unit, its interval where it has one, and its source. `KEYS.md` of the toolkit release defines every key and every array.
- `<ID>_results_long.csv` and `<ID>_results_overview.xlsx`: the same scalars for reading.
- `<ID>_full_report.md` and `.docx`, with `<ID>_keys.csv`: every number of the report and the key it was written from.
- `<ID>_report_sheet.pdf`: two pages, point estimates only.
- `<ID>_spec.yaml` with its lock, the data report and the analysis log: the decisions of the analysis.
- Level publication: the bootstrap and random-effects comparisons, the full figure set and the Stata validation kit.

## Writing with keys
1. Draft every number as `{key|spec}`, for example `{fv.AUC|ci1%}` or `{arrays.areas.fv[cntry=AB].p|1%}`. The specs are listed in `KEYS.md`.
2. Render the passage: `python -m hub.write_with_keys --results <ID>_results_locked.json --passage draft.md --section <name> --keys <text>_keys.csv --out passage.md`.
3. Check the whole text: `python -m hub.check_report --results <ID>_results_locked.json --spec <ID>_spec.yaml --text <text>.md --keys <text>_keys.csv [--ris references.ris]`. It must give 0 failures.

No number is typed by hand or taken from an earlier analysis, a document or memory. A number the toolkit does not give is a new release of the toolkit, not a calculation in the writing project.

## Terms
The terms of the ESS preprint: coAUC, coAUC*, coAUC*EAR, <area> ARD*, shared stratum ARD component (δ), stratum ARD modification component (γ), CCI, G, CMI, VPC*. `docs/reporting_rules.md` of the toolkit release holds the rules for numbers, terms, content and style that the check enforces.

## Citing
The toolkit release with its DOI, the engine with the S-MAIHDA preprint and the DOI of the engine version, and the study repository of the analysis with its DOI when it is published.
