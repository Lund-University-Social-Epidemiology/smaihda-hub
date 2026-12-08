> How the chats, the stops and a release fit together: `docs/maintenance/README.md`.

# Build chat: maintenance of smaihda-hub

Version 4.2 (2026-12-07, Johan; 3.1 in v1.1.0: the pointer to `docs/maintenance/README.md`; 4.0 in v1.4.0: packages, the golden job on the tested commit (E1), the stress test in the golden job (E5), the build log of the current chat only (E6), the review of STOP A by type of release (E3), from the review of v1.3.0; 4.1 in v1.5.0: the chat reads this file itself and states its version and commit, the task, the plan of STOP A and the report of STOP B committed on the branch (item j), and the check of the tested commit (item f); after round 2 of the review of STOP B of v1.5.0 (R1), release step 1: a tested commit made again leaves out the checklist and the report of STOP B of the earlier round; 4.2 in v1.6.0: the open `next-build` issues read in step 2 and closed by the pull request in release step 3, the tests of a package run in the session of the build with no golden job dispatched, and a commit of STOP A with `[skip ci]` (5.5 and 5.8 of the plan of v1.6.0, D16 and D20)). It replaces build prompt 2.3 (`docs/design/build_prompt.md`), which built v1.0.0 and is kept as history.

Johan starts a build chat, in a project of Claude Code a thread of the project and in the hub project of claude.ai a new chat, by saying that it is a build chat and giving the task, for example "This is a build chat for v<version>. Read the build prompt on main and confirm its version. Task: …". The chat reads this file on `main` itself and states in its first answer this version line and the commit of `main` it read it at, which Johan compares with GitHub. Pasting the file ("Copy raw file") is the fallback when the chat cannot reach GitHub, and the chat then states the version line of the pasted text. Everything a build chat needs is in this file, the repository and the hub project. No other chat or project is needed.

## Permission given with this prompt
I, Johan, allow you to attach `Lund-University-Social-Epidemiology/smaihda-hub` with push access in this chat. You commit only on a branch `build/v<version>` that you create from `main`, and you may dispatch the workflow `tests` on that branch. A change to the engine `smaihda` is a release of the engine, prepared in a build chat that first asks for push access to `smaihda`. I perform every merge into `main`, every tag, every release, every deletion of a branch and every change of visibility myself in the GitHub web interface. You prepare them and check them afterwards.

## Start
1. Attach `smaihda-hub`, clone `main` and run `git submodule update --init engine`, then `bash setup.sh`. The ESS stratum table is a file of the hub project (`ESS_tabla_estratos_n_casos.csv`; in a project of Claude Code `/mnt/project-files/ESS_tabla_estratos_n_casos.csv`). It is never committed. Give its path in `SMAIHDA_ESS_TABLE`.
2. Read in this order: the task; the open issues of `smaihda-hub` labelled `next-build` (`gh api "repos/Lund-University-Social-Epidemiology/smaihda-hub/issues?labels=next-build&state=open&per_page=100"`), each a proposal of an analysis or a review, which the plan takes in or defers with a reason; `docs/build_log.md` (the section of the build before, the current "Next step" and "Requests for later versions"); `CHANGELOG.md`; `claude/HUB_changelog.md` of the hub project (the release in force); `docs/maintenance/release_checklist.md`; `docs/how_the_hub_works.md`; and the code the task touches. The history of earlier builds is in `docs/history/`, read only where the task needs it.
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
   - for a large release, the packages in which it is built, and the plan of each;
   - any question.
   The plan is committed on the branch, so that a review chat reads it there (from v1.5.0, item j). Create `build/v<version>` from `main`, commit only `docs/releases/v<version>_task.md` (the task as given, verbatim, with the attachments named) and `docs/releases/v<version>_stop_a.md` (the plan), push, and name the commit in the report to Johan. Both are records outside `MANIFEST.sha256`. A new round revises the plan in place, adds the reply that led to it to the task, and is committed and named in the same way. Nothing else is committed before the approval. A commit of STOP A carries `[skip ci]` in its message wherever a push would start the fast job, since it changes only records.
   Wait for Johan's approval. A review chat checks the plan of a minor or a major version before Johan approves it (`docs/maintenance/review_prompt.md`); for a patch Johan decides whether it is needed. Johan starts it with one line ("This is a review chat for STOP A of v<version>") and pastes its reply into the build chat.
5. After the approval, the first commit records the approval and its last reply in the plan and the task, and moves the finished section of the build before from `docs/build_log.md` verbatim to `docs/history/build_log_v<version of that build>.md`, before the tested commit, since `docs/history/` is inside the manifest. Then the section of this build chat begins in `docs/build_log.md` with the checks of the release in force (step 1 of "After Johan's release"), unless the build before recorded them.

## Build
- Commit in small steps, with messages that name the request. Change only what the task asks. Report anything else you find as a new request, not as a fix.
- A large release is built in the packages of STOP A, in their order, each with its own commits. At the end of a package: regenerate `MANIFEST.sha256` (and `KEYS.md` where keys change), run the fast tests and the tests that the package touches in the session of the build with the ESS stratum table, commit and push, then run every test with `python3 tests/run_tests.py all` on the last commit of the package (the stress test among them), and update "Next step" in the build log. No golden job is dispatched for a package: a push to a build branch starts no run of GitHub Actions, and the golden job runs on GitHub on the tested commit (release step 1) and on the tag (from v1.6.0, D20, which saves the minutes of GitHub Actions). Fix a failure before the work goes on, and record each run with its result in the build log.
- A defect that a check can catch gets a planted error and a clean control.
- A wording rule that takes words from the specification is checked against every test spec: VT, Malmö, the synthetic specs, the S8 toy, minn, and the word sets of the wording test.
- A change of the report sheet is measured on the sheets with two or three outcomes.
- No program computes a measure in a way that differs from the engine or from SI-B of the ESS preprint. A conflict stops the work.
- Regenerate `KEYS.md` with `python -m hub.catalogue > KEYS.md` and `MANIFEST.sha256` with `python -m hub.manifest --write`.
- No file of a tag states its own release status ("in preparation", "not yet released", "until v1.0.0 is released"). The release status is on GitHub Releases and in `claude/HUB_changelog.md`. The files of the stops (`docs/releases/v<version>_task.md`, `_stop_a.md`, `_stop_b.md`) describe the build, never the release status of a tag. `CHANGELOG.md` names each version with the date of its tested commit.
- Keep `docs/build_log.md` short. It holds:
  - the section of this build chat, of at most about one page: what was asked, what was built, each decision with its source (USER, METHOD, ESS, VT), and each check with its result;
  - the list "Requests for later versions", open requests only;
  - one current section "Next step".
  Delete a superseded next step; do not keep it. The finished sections of earlier builds are in `docs/history/`.

## Release
Follow `docs/maintenance/release_checklist.md`.
1. **The tested commit and its two runs.** Push the tested commit, and while it is the head of the branch dispatch the golden job on the branch (`workflow_dispatch` of the workflow `tests`). A dispatched run takes the head of the branch at that moment, so no later commit is pushed before it has started; check that its `head_sha` is the tested commit. At the same time run every test on the tested commit with the ESS table: `python3 tests/run_tests.py all --out <work folder> --report <path outside the repository>`. Every test must pass, and none may be skipped. Then `python -m hub.manifest --tested <tested commit>` must give 0 problems: the tree holds no filled checklist and no report of STOP B of its own version, and the `CHANGELOG.md` entry carries the committer date of the tested commit (item f). A tested commit made again after a review updates the date of its entry. A tested commit made again after a review starts from the head of the earlier round and leaves out its checklist and its report of STOP B; `python -m hub.manifest --tested` finds either. The stress test runs in the golden job; the local run may leave it out with `--no-stress` only when the diff from the release in force touches neither the report sheet, the figures nor the tables (`hub/report_sheet.py`, `hub/figures/`, `hub/tables.py`), and `TEST_REPORT.md` then says where it ran. Read the result of the golden job.
2. Make the records commit, which is the target of the release. It holds:
   - `TEST_REPORT.md` of the local run;
   - the release notes `docs/releases/v<version>_notes.md`, the notes only, with no placeholder;
   - the build log.
   The target differs from the tested commit only in these records, which are outside the manifest and read by no test. `CHANGELOG.md`, the README and every other file of the manifest belong to the tested commit.
3. Make the checklist commit, the head of the branch, with `docs/releases/v<version>_checklist.md` from the template of `docs/maintenance/release_checklist.md`, the report of STOP B (step 4) as `docs/releases/v<version>_stop_b.md`, and the build log. The checklist gives:
   - the target commit (full SHA), the tag and the title;
   - the SHA-256 of `MANIFEST.sha256`, `KEYS.md`, `TEST_REPORT.md` and the notes;
   - the golden run on the tested commit;
   - Johan's steps.
   Open a draft pull request from the branch into `main`. Its body names each open `next-build` issue that the release fixes with "Closes #n", one per line, so that Johan's merge closes them; an issue that the release defers stays open and is named in the report of STOP B.
4. **STOP B, the report**, for Johan and for a review chat, committed in the checklist commit (step 3) so that the review reads it on the branch, with the packages one by one, so that the review can take them in turn:
   - the tested commit and the target;
   - the files changed, and why;
   - the tests and the golden run;
   - the SHA-256 values;
   - anything not done.
   The file cannot name the commit that adds it, the head of the branch, which the build chat names in its report to Johan. Johan starts a review chat with one line ("This is a review chat for STOP B of v<version>"), which reads `docs/maintenance/review_prompt.md` of the branch and the report on the branch, and returns with its verdict. A revision after the review makes the three commits again.

## After Johan's release
Johan reports "release done" in this chat, or in a new build chat that reads the build log first.
1. Check the release with the GitHub API:
   - the tag is on the target;
   - `main` contains the target through a merge commit;
   - the submodule `engine/` on `main` is the pinned commit;
   - the workflow `release assets` passed on the release, its `head_sha` the target (it checked the notes against the notes file, line endings aside, and attached the three files of the target), and the SHA-256 of the three attachments equal those of the checklist;
   - the golden job on the tag passed;
   - squash and rebase merging are still turned off;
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
