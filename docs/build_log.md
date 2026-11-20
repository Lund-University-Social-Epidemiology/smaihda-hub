# Build log

Every step of the build of smaihda-hub, the decision taken with its source, and each check with its result. Sources: USER (Johan Öberg), VT (the waiting-times analysis package), ESS (the ESS S-MAIHDA package), METHOD (the S-MAIHDA preprint and ESS SI-B).

Agent: Claude (Anthropic), model claude-opus-5-5.

## 2026-11-20. Design

| Step | Decision (source) | Check and result |
|---|---|---|
| Purpose | A hub that structures uploaded data, runs smaihda and delivers locked results, a full report and a report sheet. It does not write manuscripts (USER) | |
| Platform | The hub runs as a Claude project. The code lives in GitHub repositories, pinned by release tag and commit, and is never edited in an analysis chat (USER) | |
| Repositories | `smaihda` (engine) and `smaihda-hub` (pipeline) in the organisation of the Unit for Social Epidemiology, private until the preprints of the waiting-time and ESS studies are public and the co-authors agree (USER, with Juan Merlo) | Claude GitHub App installed on the organisation. Both repositories visible to Claude with push access |
| Licences | Hub code MIT, documentation CC BY 4.0, data per file. The engine's licence is chosen by its authors. Creative Commons advises against its licences for software (USER) | `LICENSE` (MIT) on `main`, `LICENSE-docs` added on `build/v1.0.0` |
| Data gate | Only published aggregated statistics and openly licensed anonymised survey microdata. The licence of each data file is recorded, and data that may not be redistributed are referenced, not copied (USER) | |
| Design documents | Project instructions, build prompt and request template committed to `docs/design/` | |
| Control of publication | Claude never changes visibility, creates, deletes or transfers a repository, merges into `main`, tags, releases, or pushes data or analysis outputs without an explicit request in the chat. Publication is Johan's manual step (USER) | Organisation settings changed at USER's request: members can no longer change repository visibility or delete or transfer repositories, only owners can. Checked after reload. The Claude GitHub App has read-only access to repository administration |
| Studies | One private repository per study in the organisation, created by Johan. Claude pushes an analysis package there only on request. At publication Johan makes it public and archives a release with a DOI (USER) | |
| Timing | The repositories become public when the waiting-time study, the first publication to mention them, is submitted or posted as a preprint. The S-MAIHDA and ESS preprints are already public under CC BY 4.0 (USER) | medRxiv pages of both preprints read: version 2 of each, CC BY 4.0 |
| Build inputs | The complete supplementary material of the S-MAIHDA and ESS preprints, the VT package v1.9.1 and the VT tools (USER) | |
| Reproduction without Claude | A study's results must be reproducible from its specification and data with the commands in the README alone, without Claude. Test 8 of the build prompt, run in GitHub Actions (USER) | |

## 2026-11-20. First build chat, stopped at step 1

| Step | Decision (source) | Check and result |
|---|---|---|
| Step 1, first attempt | Stopped because the VT package was missing. Nothing committed (build chat) | Inputs unpacked and hashed. The S-MAIHDA supplement ships engine v1.9.0 and the ESS supplement v1.10.0. The two Python engines gave identical output on the Malmö table, apart from the version line. R was not installed |
| ESS stratum table | Not in the ESS preprint: left out because ESS data are licensed CC BY-NC-SA 4.0. Never committed. The golden ESS test reads it from a path given at run time and is skipped in GitHub Actions with the reason stated (USER) | README of SI-7 in the ESS supplement |
| Engine licence | No licence file in `smaihda` until the authors decide. The deleted `LICENSE.md` was CC BY-NC 4.0. The published versions are available under CC BY 4.0 with the preprints (USER) | |
| Malmö table | Added as a public engine test that runs in GitHub Actions, CC BY 4.0 with attribution (USER) | |
| Engine layout and pin | `stata/`, `python/`, `r/`, one commit per published version mirroring its files. Pin v1.10.0 if the golden VT case is identical under v1.9.0 and v1.10.0 in Python and R (USER) | |
| Build prompt | Version 2 written with these decisions, push permission stated in the prompt, R installed in step 0 | `docs/design/build_prompt.md` |
| VT input | `VT_SMAIHDA_package_v1.9.1_for_hub.zip`: the VT package v1.9 full reduced to v1.9.1, with HUB_BUILD_NOTES.md, a manifest and the reconstructed Stata rebuild do-file. The ESS stratum table is not in it (USER) | Archive intact. The 8 SHA-256 recorded in the locked file match. The raw extract is identical to the project file of the waiting-time project. `SI-2c_ESS_validation.txt` compares with ESS v1.23 |
| Licences, final | `smaihda`: CC BY 4.0, the licence of its published versions, full legal code on `build/v1.0.0`. `smaihda-hub`: MIT for the code with the copyright line "The smaihda-hub authors (see CITATION.cff)", since the unit is not a legal person, and the full CC BY 4.0 legal code in `LICENSE-docs`. Settled once and for all (USER) | Licence texts taken unmodified from the SPDX licence list and compared with it |
