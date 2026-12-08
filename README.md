# smaihda-hub

**What the hub is.** You give it a published table of health statistics, or open survey data, with a share of cases (a binary outcome) by area and by sociodemographic group. It gives you back an analysis by Simple-Means MAIHDA (S-MAIHDA), which describes how much of the differences between individuals the areas and the intersectional strata structure (Merlo et al. 2026, doi:10.64898/2026.08.17.26360592). Where the source reports the areas alone or the sociodemographic strata alone, as a one-way table of a published article or report does, the analysis has that grouping alone, and the hub reads such a table from its PDF and checks every printed share and total. Only statistics already published in aggregated form and open anonymised survey data are analysed.

**What you receive.** A package with:
- a file of locked results: every measure with its interval and its provenance;
- a full report in English (Markdown and Word), with every number written from the locked results and checked against them;
- a two-page report sheet (PDF), in English or in Swedish;
- the data report, the locked specification and the log of the analysis.

**How to order an analysis.**
1. Fill in the request in Word: [`templates/request_template.docx`](templates/request_template.docx).
2. Attach it, with the data file as it is published (CSV or Excel), to a new analysis chat of a Claude project set up for the hub ([user guide, Route A](docs/user_guide.md#4-route-a-with-an-ai-assistant)), or run the hub yourself with Python ([Route B](docs/user_guide.md#5-route-b-by-hand-with-python)).
3. The request chooses how the analysis runs. Stop at exceptions, the default, runs to the package unless the data show a case that the request leaves open, and then asks you. Stop at each step asks you to approve the data report and the draft specification before the analysis runs. In both, the package is reviewed before you receive it.

**How to cite.** The hub through [`CITATION.cff`](CITATION.cff). The method with Merlo J, Bashir NZ, Rodriguez-Lopez M, Khalaf K, Öberg J, Perez-Vicente R. Describing health inequalities without distortion: Simple-Means MAIHDA vs Random-Effects MAIHDA. Version 2. medRxiv. 2026. doi:10.64898/2026.08.17.26360592. The engine with Merlo J, Bashir NZ, Rodriguez-Lopez M, Khalaf K, Öberg J, Perez-Vicente R. smaihda: Simple-Means MAIHDA for binary outcomes in Stata, Python and R. Version 1.10.0. Zenodo. 2026. doi:10.5281/zenodo.24404839. The hub follows the measures and the six questions of Merlo J, Öberg J, Rodriguez-Lopez M, Perez-Vicente R. Inequalities in self-rated health across European Union countries: a Simple-Means MAIHDA demonstration using the European Social Survey. Version 2. medRxiv. 2026. doi:10.64898/2026.10.20.26366006.

## How the parts fit together

![How the parts fit together: GitHub with the hub and the engine; route A, a project of Claude Code or of claude.ai with the analysis chat, the build chat and the review chat; routes B and C without AI; the requester and the maintainer](docs/figures/hub_overview.svg)

## Authors
Johan Öberg (ORCID 0000-0002-0701-5155) and Juan Merlo (ORCID 0000-0001-8379-9708), Unit for Social Epidemiology, Faculty of Medicine, Lund University. See `CITATION.cff`.

## Contact
Johan Öberg, Unit for Social Epidemiology, Faculty of Medicine, Lund University, johan.oberg@med.lu.se.

## For those who check the work
- How the hub works, how to get and run the code, the specification, the checks and the tests: [`docs/how_the_hub_works.md`](docs/how_the_hub_works.md).
- What the hub does, refuses and warns about: [`docs/scope.md`](docs/scope.md).
- Reproducing a published study: [`docs/reproducing.md`](docs/reproducing.md).
- The repositories, the engine and the licences in full: [`docs/licences.md`](docs/licences.md). Code under MIT, documentation under CC BY 4.0.
- The changes of each version: [`CHANGELOG.md`](CHANGELOG.md). Maintaining the hub: [`docs/maintenance/README.md`](docs/maintenance/README.md).
- The hub is built and run with Claude (Anthropic); all computation is done by the code in this repository and the pinned engine, and every step of the build is recorded in `docs/history/` and `docs/build_log.md`.
