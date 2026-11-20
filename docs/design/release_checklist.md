# Release checklist (step 5)

Prepared by Claude, performed by Johan in the GitHub web interface (build prompt 2.3, step 5). Claude fills in the `smaihda-hub` part when the tests of step 3 pass and Johan has approved step 4. After the releases Claude checks each tag and its notes and records the result in `docs/build_log.md`.

Status: steps 1 and 2 done on 2026-11-20 (Johan). The `smaihda` releases are archived on Zenodo, and `smaihda` is public. Checked by Claude, see `docs/build_log.md`.

## Order

1. `smaihda`: merge the pull request `build/v1.0.0` → `main`.
2. `smaihda`: create the releases `v1.9.0` and `v1.10.0`.
3. `smaihda-hub`: merge the pull request `build/v1.0.0` → `main`, after the step 4 STOP.
4. `smaihda-hub`: create the release `v1.0.0`.
5. Tell Claude in the chat, which then checks every tag against this list.

## Merging a pull request

- Use **Create a merge commit**. Do not use squash or rebase: both give new commits, so the commits named below and the engine commit that the hub's submodule pins (`1ec2dc4`) would not be in the history of `main`.
- Keep the branch `build/v1.0.0` until Claude has checked the releases.

## Creating a release with a tag on a given commit

Releases → Draft a new release → Choose a tag: type the tag name and choose "Create new tag on publish" → Target: open the menu, choose Recent commits and pick the commit whose SHA begins as given below. Check the full SHA before publishing. Paste the title and the notes. Leave "Set as a pre-release" unticked.

The notes are only the text given for each release: for `smaihda` the text inside the code block, for `smaihda-hub` the whole content of `docs/design/release_notes_v1.0.0.md`, which holds nothing else. Never paste this checklist. A release that is published with the wrong notes is deleted and created again from the same tag before Zenodo archives it, as was done for the `smaihda` releases on 2026-11-20. A release created from an existing tag keeps the tag's commit.

## `smaihda` v1.9.0

| Field | Value |
|---|---|
| Tag | `v1.9.0` |
| Target commit | `6daa02248cbda03a859d8b1ae622046296142b4c` |
| Title | `smaihda v1.9.0` |
| Set as latest | No (v1.10.0 is the latest) |
| Attachments | None |
| Status | Published 2026-11-20, DOI 10.5281/zenodo.24404838 |

Notes:

```
Version 1.9.0 of smaihda (6 October 2026), as published with the S-MAIHDA preprint, version 2: S1 File (the Stata package), S2 File (Python) and S3 File (R), unchanged.

Files and SHA-256:
- stata/smaihda.ado 8c20e12bf4e46769f16f7c34a7ef58380356c56a9025eafa1e49b41dfe35f3f5
- stata/smaihda.sthlp bfd5579652dd7e69321c1f05fca56216299b77088f8b52296e4912db4fda5811
- stata/smaihda.pkg f0da7aad8702f6dbbe8a02e16a9189ff8c9cb5d678a308d4bd69dad13e6e001f
- stata/smaihda_v1.9.0_test.do 6202e15973917c0ca699fdf39f5c7c6ca2d6bb3e8af57501ec385e6e729bf606
- python/S2_File_smaihda_python.py bba79450a8bc6f967418aa9ba2560ca855a2900c72268150e9ce1a01ffd2f54f
- r/S3_File_smaihda_R.R 7ae45a7e120c8fa322dcf2c6f3f22d2f1098b1c6cff0676cebe5b3e720e5da6e

How to cite: Merlo J, Bashir NZ, Rodriguez-Lopez M, Khalaf K, Öberg J, Perez-Vicente R. Describing health inequalities without distortion: Simple-Means MAIHDA vs Random-Effects MAIHDA. Version 2. medRxiv. 2026. doi:10.64898/2026.08.17.26360592.

Licence: CC BY 4.0, with attribution to the authors and the S-MAIHDA preprint.
```

## `smaihda` v1.10.0

| Field | Value |
|---|---|
| Tag | `v1.10.0` |
| Target commit | `1ec2dc474f74bae9e6f8060f2b075ee85328a6a8` |
| Title | `smaihda v1.10.0` |
| Set as latest | Yes |
| Attachments | None |
| Status | Published 2026-11-20, DOI 10.5281/zenodo.24404839 (concept DOI of all versions 10.5281/zenodo.24404837) |

Notes:

```
Version 1.10.0 of smaihda (16 October 2026), as published with the ESS preprint, version 2 (S1 File, folders SI-1, SI-2 and SI-4), unchanged.

Change from v1.9.0: survey weights as an option (weights=). Without weights every number, interval limits included, is the v1.9.0 number. v1.10.0 was published without the Stata installation manifest and the test do-file of v1.9.0, so stata/ holds smaihda.ado and smaihda.sthlp only.

Files and SHA-256:
- stata/smaihda.ado 96699738415e795ff25aee1c2b76de16b9609e30eea8fdd2ee74c242abb56ec5
- stata/smaihda.sthlp 81a04d0fbd34619d5453ce8f92c10a0ec8b3fb41c87e11ea2fad44061df0426b
- python/S2_File_smaihda_python.py 0ff92f6d256f7352f74cf7fea9b9b58ea5011ffae7cb15c98b4fb4276761d5d3
- r/S3_File_smaihda_R.R 8b4be8afe30630c0cce6ed63c13b4f3a8501e854ea423935310d2c5322d13fca

How to cite: Merlo J, Bashir NZ, Rodriguez-Lopez M, Khalaf K, Öberg J, Perez-Vicente R. Describing health inequalities without distortion: Simple-Means MAIHDA vs Random-Effects MAIHDA. Version 2. medRxiv. 2026. doi:10.64898/2026.08.17.26360592.

The weights option was published with: Merlo J, Öberg J, Rodriguez-Lopez M, Perez-Vicente R. Inequalities in self-rated health across European Union countries: a Simple-Means MAIHDA demonstration using the European Social Survey. Version 2. medRxiv. 2026. doi:10.64898/2026.10.20.26366006.

Licence: CC BY 4.0, with attribution to the authors and the two preprints.
```

## `smaihda-hub` v1.0.0

Filled in by Claude when the tests pass (step 3) and Johan has approved step 4. Until then the fields marked TO FILL are open.

| Field | Value |
|---|---|
| Tag | `v1.0.0` |
| Target commit | TO FILL: the commit of `build/v1.0.0` that holds `TEST_REPORT.md` and the filled notes. It differs from the commit that `TEST_REPORT.md` was produced from only in `TEST_REPORT.md`, `docs/design/release_notes_v1.0.0.md` and `docs/build_log.md`, which Claude checks with `git diff` |
| Title | `smaihda-hub v1.0.0` |
| Set as latest | Yes |
| Attachments | `MANIFEST.sha256`, `KEYS.md`, `TEST_REPORT.md` of that commit |
| Notes | The whole content of `docs/design/release_notes_v1.0.0.md` at the target commit, and nothing else. Claude checks before publication that the file holds no "TO FILL" |
