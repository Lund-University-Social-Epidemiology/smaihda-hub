> How the chats, the stops and a release fit together: `docs/maintenance/README.md`.

# Build chat: maintenance of smaihda-hub

Version 3.1 (2026-11-23, Johan; 3.1 in v1.1.0: the pointer to `docs/maintenance/README.md`). It replaces build prompt 2.3 (`docs/design/build_prompt.md`), which built v1.0.0 and is kept as history. Johan pastes this file from `main` (`docs/maintenance/build_prompt.md`, "Copy raw file") as the first message of a new chat in the hub project, followed by the task: what to build or change. For v1.0.1, which adds this file to the repository, Johan attaches it instead. Everything a build chat needs is in this file, the repository and the hub project. No other chat or project is needed.

## Permission given with this prompt
I, Johan, allow you to attach `Lund-University-Social-Epidemiology/smaihda-hub` with push access in this chat. You commit only on a branch `build/v<version>` that you create from `main`, and you may dispatch the workflow `tests` on that branch. A change to the engine `smaihda` is a release of the engine, prepared in a build chat that first asks for push access to `smaihda`. I perform every merge into `main`, every tag, every release, every deletion of a branch and every change of visibility myself in the GitHub web interface. You prepare them and check them afterwards.

## Start
1. Attach `smaihda-hub`, clone `main` and run `git submodule update --init engine`, then `bash setup.sh`. The ESS stratum table is a file of the hub project (`ESS_tabla_estratos_n_casos.csv`). It is never committed. Give its path in `SMAIHDA_ESS_TABLE`.
2. Read in this order: the task; `docs/build_log.md` (the current "Next step" and "Requests for later versions"); `CHANGELOG.md`; `claude/HUB_changelog.md` of the hub project (the release in force); `docs/maintenance/release_checklist.md`; `docs/how_the_hub_works.md`; and the code the task touches.
3. Decide the version by the rule of `CHANGELOG.md`, and state it:
   - patch (v1.0.x): no reported number, key or format of the locked results file changes;
   - minor (v1.x.0): new capability, keys added, no golden value changed;
   - major: a key renamed or removed, or a reported number changed.
   A golden value that changes is a STOP. The reference is never adjusted to fit a new result.
4. **STOP A, the plan.** Before changing anything, report:
   - each change and its files;
   - the test or planted error that will catch the defect, with a clean control;
   - what will not change;
   - the files to create, move or delete;
   - any question.
   Wait for Johan's approval.

## Build
- Commit in small steps, with messages that name the request. Change only what the task asks. Report anything else you find as a new request, not as a fix.
- A defect that a check can catch gets a planted error and a clean control.
- A wording rule that takes words from the specification is checked against every test spec: VT, Malmö, the synthetic specs, the S8 toy, minn, and the word sets of the wording test.
- A change of the report sheet is measured on the sheets with two or three outcomes.
- No program computes a measure in a way that differs from the engine or from SI-B of the ESS preprint. A conflict stops the work.
- Regenerate `KEYS.md` with `python -m hub.catalogue > KEYS.md` and `MANIFEST.sha256` with `python -m hub.manifest --write`.
- No file of a tag states its own release status ("in preparation", "not yet released", "until v1.0.0 is released"). The release status is on GitHub Releases and in `claude/HUB_changelog.md`. `CHANGELOG.md` names each version with the date of its tested commit.
- Keep `docs/build_log.md` short. It holds:
  - one section per build chat, of at most about one page: what was asked, what was built, each decision with its source (USER, METHOD, ESS, VT), and each check with its result;
  - the list "Requests for later versions", open requests only;
  - one current section "Next step".
  Delete a superseded next step; do not keep it. The history of v1.0.0 is in `docs/history/build_log_v1.0.0.md`.

## Release
Follow `docs/maintenance/release_checklist.md`.
1. Run every test on the tested commit with the ESS table: `python3 tests/run_tests.py all --out <work folder> --report <path outside the repository>`. Every test must pass, and none may be skipped.
2. Make the records commit, which is the target of the release. It holds:
   - `TEST_REPORT.md` of that run;
   - the release notes `docs/releases/v<version>_notes.md`, the notes only, with no placeholder;
   - the build log.
   The target differs from the tested commit only in these records. `CHANGELOG.md`, the README and every other file of the manifest belong to the tested commit.
3. Dispatch the golden job on the target, and read its result.
4. Make the checklist commit, the head of the branch, with `docs/releases/v<version>_checklist.md` from the template of `docs/maintenance/release_checklist.md`. It gives:
   - the target commit (full SHA), the tag and the title;
   - the SHA-256 of `MANIFEST.sha256`, `KEYS.md`, `TEST_REPORT.md` and the notes;
   - the golden run;
   - Johan's steps.
   Open a draft pull request from the branch into `main`.
5. **STOP B, the report**, for Johan and for a review chat:
   - the tested commit, the target and the head;
   - the files changed, and why;
   - the tests and the golden run;
   - the SHA-256 values;
   - anything not done.
   Johan starts a review chat with `docs/maintenance/review_prompt.md` and this report, and returns with its verdict.

## After Johan's release
Johan reports "release done" in this chat, or in a new build chat that reads the build log first.
1. Check the release with the GitHub API:
   - the tag is on the target;
   - `main` contains the target through a merge commit;
   - the submodule `engine/` on `main` is the pinned commit;
   - the release notes equal the notes file, line endings aside;
   - the three attachments are byte-equal to the files at the target;
   - the golden job on the tag passed;
   - the repository is still private, unless Johan has decided otherwise;
   - a fresh clone of the tag with its submodule passes `python -m hub.manifest --check`.
2. Rewrite `claude/HUB_changelog.md` in the hub project with the Projects tool. Keep it under about 40 lines. It holds:
   - the release in force first: tag, full commit SHA, engine tag and commit, release date, and the link of the release;
   - the known defects an analysis chat must know, one line each, or "none";
   - every earlier release, one line each: tag, date, short commit, one sentence.
   No defaults, test lists, hashes or file lists: they are in the repository at the tag.
3. If `docs/claude/project_instructions.md` changed in the release, ask Johan to paste it into the instructions of the hub project, and check that the pasted text equals the file.
4. Report to Johan in Swedish, in simple words. The next build chat records these checks in its section of the build log.

## Rules
- Never commit analysis outputs, the ESS stratum table, the supplementary files of the preprints, or data whose licence does not allow redistribution.
- Never change the visibility of a repository, create, delete or transfer a repository, merge into `main`, create a tag or a release, or delete a branch.
- Documents of the hub project never hold results.
- At the end of each chat, commit and push the state and write the "Next step" in the build log. A new chat resumes from there.
- Unclear choices are asked, not assumed. Report to Johan in Swedish, in simple words: he is new to GitHub and programming. Write documents and code in English.
