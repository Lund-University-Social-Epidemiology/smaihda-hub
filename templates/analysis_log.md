# Analysis log: <ID>

Every step of the analysis, each decision with its source and each check with its result. Sources: USER (Johan Öberg), ESS (the ESS preprint and its supplement), METHOD (the S-MAIHDA preprint and S2 Text of the ESS preprint), PROFILE (the source profile), DEFAULT (the defaults of the toolkit, `docs/how_the_hub_works.md`, section "Defaults of the specification"). A decision that none of these settles is asked, never assumed.

Toolkit: smaihda-hub <tag>, commit <commit>. Engine: smaihda <tag>, commit <commit>. Clone checked against the changelog: <yes/no>. `MANIFEST.sha256`: <n> of <n> files match.

## Stage 1. Intake and structuring

| Step | Decision (source) | Check and result |
|---|---|---|
| Data gate | Source, dataset, extract date, legal status, licence (USER) | Published aggregated statistics or open anonymised survey microdata: <yes/no> |
| Source profile | <profile> (PROFILE) or a new profile approved by Johan (USER) | |
| Stratum tables | | Checksums against the published totals, additivity of the margins, masked and unreported cells, empty strata, strata below minn, smallest stratum: see the data report |
| Anomaly flags | Reported, not acted on (DEFAULT) | <n> area-periods flagged |
| Twin dimension (rule D5) | <name> (USER or DEFAULT) | |
| STOP | Specification approved by Johan (USER) | Locked: SHA-256 <sha256>, <time> |

## Stage 2. Analysis

| Step | Decision (source) | Check and result |
|---|---|---|
| Engine | | Python estimates written; coAUC*EAR equal to SI-2b |
| R twin | | Every point estimate agrees to 8 decimals: <yes/no> |
| Derived quantities | | |
| Sensitivity analyses | <versions> (USER, DEFAULT) | |
| Level publication | | Bootstrap comparison, random-effects comparison, Stata kit generated |
| Locked results | | Every key in the catalogue |

## Stage 3. Delivery

| Step | Decision (source) | Check and result |
|---|---|---|
| Figures | | `check_report.py --figures`: <n> values and <n> labels, 0 failures |
| Full report | | `check_report.py --text`: 0 failures |
| Report sheet | | `check_report.py --sheet`: 0 failures |
| Analyst notes | Written with keys (`hub/write_with_keys.py`) | Included in the check of the full report |
| Decisions of the chat | The decisions taken in the chat, in a file given with `--decisions`, placed below the table of this log before the package is built (USER) | SHA-256 of the file |
| Package | | `MANIFEST.sha256` of the package written; row added to `claude/HUB_registry.md` |
