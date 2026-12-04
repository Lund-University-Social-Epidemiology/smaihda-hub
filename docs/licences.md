# Repositories and licences

The two repositories, the versions of the engine, and the licences in full. Moved from the README.

## Repositories
- `smaihda-hub` (this repository): the pipeline, templates, tests and documentation. Private until the study of waiting times, the first publication that mentions it, is submitted or posted as a preprint.
- `smaihda` (https://github.com/Lund-University-Social-Epidemiology/smaihda): the S-MAIHDA engine in Python, R and Stata. Public. Each version is the one published with a preprint, archived on Zenodo with a DOI, and pinned here as the submodule `engine/` at a fixed commit. Licensed under CC BY 4.0, the licence under which its authors published it with the S-MAIHDA and ESS preprints.

| Engine version | Commit | DOI |
|---|---|---|
| All versions (concept DOI) | | 10.5281/zenodo.24404837 |
| v1.9.0 | `6daa02248cbda03a859d8b1ae622046296142b4c` | 10.5281/zenodo.24404838 |
| v1.10.0, pinned in `engine/` | `1ec2dc474f74bae9e6f8060f2b075ee85328a6a8` | 10.5281/zenodo.24404839 |

## Licences
- Code: MIT, see `LICENSE`. The templates under `templates/` are under the same MIT licence, with the code.
- Documentation (the README and `docs/`): CC BY 4.0, see `LICENSE-docs`.
- The inputs and references of the golden cases under `tests/golden/`: published by others (or, for the waiting-time study, computed from published data), used unchanged, each file under its own licence (CC0 1.0 or CC BY 4.0 with attribution), listed in `tests/golden/LICENSES.md`.
- `hub/third_party/SI-4b_compare_re_R.R`: published with the ESS preprint, used unchanged, CC BY 4.0 with attribution (`hub/third_party/LICENSES.md`).
- The synthetic data under `tests/synthetic/data/`: MIT, with the code.
- The engine under `engine/` (the `smaihda` submodule): CC BY 4.0, see its own `LICENSE`.

The stratum table of the European Social Survey used by the golden ESS test is never part of the repository: it is derived from ESS data licensed under CC BY-NC-SA 4.0, and is rebuilt from the ESS files with the program in `tests/golden/ess/reference/SI-7_Data/` (see `tests/golden/ess/README.md`).
