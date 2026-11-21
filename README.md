# smaihda-hub

An analysis hub for Simple-Means MAIHDA (S-MAIHDA). It takes published aggregated statistics or open survey microdata, structures them into intersectional strata, runs the smaihda program, and delivers a locked results file, a full analysis report and a report sheet. Every number in a report is written from the locked results file through a key, and every report is checked against that file before delivery.

**Status: under construction, private.** The design is in `docs/design/`. Version 1.0.0 is built from the analysis package of a study of waiting times in Swedish specialised care and from the package of an S-MAIHDA application to the European Social Survey, and is tested against both before release.

## Repositories
- `smaihda-hub` (this repository): the pipeline, templates, tests and documentation. Private until the study of waiting times, the first publication that mentions it, is submitted or posted as a preprint.
- `smaihda` (https://github.com/Lund-University-Social-Epidemiology/smaihda): the S-MAIHDA engine in Python, R and Stata. Public. Each version is the one published with a preprint, archived on Zenodo with a DOI, and pinned here as the submodule `engine/` at a fixed commit. Licensed under CC BY 4.0, the licence under which its authors published it with the S-MAIHDA and ESS preprints.

| Engine version | Commit | DOI |
|---|---|---|
| All versions (concept DOI) | | 10.5281/zenodo.24404837 |
| v1.9.0 | `6daa02248cbda03a859d8b1ae622046296142b4c` | 10.5281/zenodo.24404838 |
| v1.10.0, pinned in `engine/` | `1ec2dc474f74bae9e6f8060f2b075ee85328a6a8` | 10.5281/zenodo.24404839 |

## Getting the code
```
git clone --recurse-submodules https://github.com/Lund-University-Social-Epidemiology/smaihda-hub
cd smaihda-hub
bash setup.sh
```
Cloning this repository needs read access to it while it is private. The engine is fetched from the public `smaihda` repository without a credential, so GitHub Actions and the analysis chats need no token or repository secret for it. `setup.sh` stops if `engine/` is not at the pinned commit, installs R and lme4 and the Python packages if they are absent, and records the versions in `environment_versions.txt`. The commands that run an analysis are documented here when the command line is complete (step 8 of the build).

## Method
S-MAIHDA is described in Merlo J, Bashir NZ, Rodriguez-Lopez M, Khalaf K, Öberg J, Perez-Vicente R. Describing health inequalities without distortion: Simple-Means MAIHDA vs Random-Effects MAIHDA. Version 2. medRxiv. 2026. doi:10.64898/2026.08.17.26360592. The hub follows the measures and the six questions of Merlo J, Öberg J, Rodriguez-Lopez M, Perez-Vicente R. Inequalities in self-rated health across European Union countries: a Simple-Means MAIHDA demonstration using the European Social Survey. Version 2. medRxiv. 2026. doi:10.64898/2026.10.20.26366006.

## How to cite
Cite the hub through `CITATION.cff`. Cite the engine with the S-MAIHDA preprint and the Zenodo DOI of the version used, for the pinned version: Merlo J, Bashir NZ, Rodriguez-Lopez M, Khalaf K, Öberg J, Perez-Vicente R. smaihda: Simple-Means MAIHDA for binary outcomes in Stata, Python and R. Version 1.10.0. Zenodo. 2026. doi:10.5281/zenodo.24404839.

## Use of generative AI
The hub is built and run with Claude (Anthropic). The design, the decisions and every step of the build, with its checks, are recorded in `docs/build_log.md`. Claude orchestrates and reports. All computation is done by the code in this repository and the pinned engine, and is tested against independent references.

## Licences
- Code: MIT, see `LICENSE`. The templates under `templates/` are under the same MIT licence, with the code.
- Documentation (this README and `docs/`): CC BY 4.0, see `LICENSE-docs`.
- Data under `data/`: each file carries its own licence, listed in `data/LICENSES.md`.
- Material under `third_party/`: published by others and used unchanged, each file under its own licence (CC BY 4.0 with attribution), listed in `third_party/LICENSES.md`.
- The engine under `engine/` (the `smaihda` submodule): CC BY 4.0, see its own `LICENSE`.

The stratum table of the European Social Survey used by the golden ESS test is never part of the repository: it is derived from ESS data licensed under CC BY-NC-SA 4.0, and is rebuilt from the ESS files with the program in `third_party/ess_si/SI-7_Data/` (see `data/README.md`).

## Authors
Johan Öberg, Unit for Social Epidemiology, Faculty of Medicine, Lund University (ORCID 0000-0002-0701-5155). See `CITATION.cff`.

## Acknowledgements
Juan Merlo and Raquel Perez-Vicente.
