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

## Authors
Unit for Social Epidemiology, Faculty of Medicine, Lund University. Contact: Johan Öberg.
