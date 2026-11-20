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
