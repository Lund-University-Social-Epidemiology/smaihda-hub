# Reproducing an analysis

How to reproduce a published study with the hub, and what a rerun reproduces. Moved from the README.

## Reproducing a published study
Each published study has its own repository, which holds the specification, the data whose licence allows redistribution (the others are referenced by source and DOI or URL), the locked results and the reports, and which names the toolkit release that produced them. Clone that release of smaihda-hub with its submodule, run `bash setup.sh`, place the data at the paths of the specification (the SHA-256 of each file is checked), and run:
```
git clone --recurse-submodules --branch <release tag> https://github.com/Lund-University-Social-Epidemiology/smaihda-hub
python run_analysis.py run --spec <study repository>/<ID>_spec.yaml --out <folder>
```
The scalars and arrays of the new `<ID>_results_locked.json` must equal those of the study repository; its `meta` block differs only in the times of creation and locking (`python -m hub.compare_results` checks this).

What a rerun reproduces: on the machines tested (the build and review sessions and the GitHub runner), every simple-means value, interval limit and array of the locked results repeats exactly with the same inputs and the pinned versions. The values of the glmer fits of the random-effects comparison (level publication) repeat at the printed precision but can differ in about the seventh significant digit between processors, since the optimiser stops at a convergence tolerance; the golden test therefore compares them under the rule stated in `tests/golden/vt/re_tolerance.py`. Within one run, Python and R must agree to 8 decimals on every simple-means point estimate.

## A gap found in an analysis
1. The gap is recorded in the analysis log of the analysis that found it, and a build chat records it as a request in `docs/build_log.md` (`docs/claude/analysis_guide.md`, section 7, "A gap").
2. A build chat fixes it on a new branch, never in an analysis.
3. It is released as a patch when no golden value changes, or as a minor version when it adds an option or a question, with every test and the golden job of GitHub Actions passing (the rule of `CHANGELOG.md`).
4. Each analysis records the hub version in its lock file; a rerun with a newer version is recorded in the analysis log.
