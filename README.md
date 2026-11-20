# smaihda-hub

An analysis hub for Simple-Means MAIHDA (S-MAIHDA). It takes published aggregated statistics or open survey microdata, structures them into intersectional strata, runs the smaihda program, and delivers a locked results file, a full analysis report and a report sheet. Every number in a report is written from the locked results file through a key, and every report is checked against that file before delivery.

**Status: under construction, private.** The design is in `docs/design/`. Version 1.0.0 is built from the analysis package of a study of waiting times in Swedish specialised care and from the package of an S-MAIHDA application to the European Social Survey, and is tested against both before release.

## Repositories
- `smaihda-hub` (this repository): the pipeline, templates, tests and documentation.
- `smaihda`: the S-MAIHDA engine (Python, R and Stata), pinned here as a submodule at a fixed version. Licensed under CC BY 4.0, the licence under which its authors published it with the S-MAIHDA and ESS preprints.

## Method
S-MAIHDA is described in the S-MAIHDA preprint by Merlo and colleagues (reference and DOI to be added once verified). The hub follows the measures and the six questions of the ESS application of S-MAIHDA.

## Use of generative AI
The hub is built and run with Claude (Anthropic). The design, the decisions and every step of the build, with its checks, are recorded in `docs/build_log.md`. Claude orchestrates and reports. All computation is done by the code in this repository and the pinned engine, and is tested against independent references.

## Licences
- Code: MIT, see `LICENSE`.
- Documentation (this README and `docs/`): CC BY 4.0, see `LICENSE-docs`.
- Data under `data/`: each file carries its own licence, listed in `data/LICENSES.md`.
- Material under `third_party/`: published by others and used unchanged, each file under its own licence (CC BY 4.0 with attribution), listed in `third_party/LICENSES.md`.
- The engine under `engine/` (the `smaihda` submodule): CC BY 4.0, see its own `LICENSE`.

The stratum table of the European Social Survey used by the golden ESS test is never part of the repository: it is derived from ESS data licensed under CC BY-NC-SA 4.0, and is rebuilt from the ESS files with the program in `third_party/ess_si/SI-7_Data/` (see `data/README.md`).

## Authors
Johan Öberg, Unit for Social Epidemiology, Faculty of Medicine, Lund University (ORCID 0000-0002-0701-5155). See `CITATION.cff`.

## Acknowledgements
Juan Merlo and Raquel Perez-Vicente.
