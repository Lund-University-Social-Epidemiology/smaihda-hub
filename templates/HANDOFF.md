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

The check reads no data file and no profile file, so it runs in the unpacked package as it stands. Add `--full-report` to check `<ID>_full_report.md` itself, with its references to tables and figures and its sentences on the sensitivity analyses.

No number is typed by hand or taken from an earlier analysis, a document or memory.

## Running the analysis again
The specification names its data files at `source.files[].path` and a profile file at `source.profile`, each relative to the specification. The package holds the data files whose licence allows it in its folder data, and a profile file beside the specification. Where the source is the table of a published PDF (`source.pdf_table`), the folder data also holds the PDF, the table profile and the record of the extraction: the run reads the table again from the PDF and stops where the CSV differs. Where `source.pdf_table.profile` is a name, it names an approved profile of `profiles/tables/` of the clone, which needs no copy. Place each file at the path the specification names, then run from a clone of the toolkit release of the analysis log, with its submodule and `bash setup.sh`:
```
mkdir -p rerun && cp <ID>_spec.yaml rerun/
mkdir -p rerun/<the folder of source.files[].path> && cp data/<data file> rerun/<source.files[].path>
cp <profile file, if any> rerun/<source.profile>
cp data/<the PDF> rerun/<source.pdf_table.pdf>                 # only with source.pdf_table
cp data/<the record of the extraction> rerun/<source.pdf_table.record>
cp data/<a drafted table profile> rerun/<source.pdf_table.profile>   # only where it is a path
python run_analysis.py run --spec rerun/<ID>_spec.yaml --out <folder>
python -m hub.compare_results <ID>_results_locked.json <folder>/<ID>_results_locked.json
```
Data that may not be redistributed are fetched from the source named in the analysis log, and their SHA-256 must equal that of the specification. The locked results of the rerun must equal those of the package; only the times of creation and locking differ. A number the toolkit does not give is a new release of the toolkit, not a calculation in the writing project.

## Terms
The terms of the ESS preprint: coAUC, coAUC*, coAUC*EAR, <area> ARD*, shared stratum ARD component (δ), stratum ARD modification component (γ), CCI, G, CMI, VPC*. `docs/reporting_rules.md` of the toolkit release holds the rules for numbers, terms, content and style that the check enforces.

## Citing
The toolkit release with its DOI, the engine with the S-MAIHDA preprint and the DOI of the engine version, and the study repository of the analysis with its DOI when it is published.
