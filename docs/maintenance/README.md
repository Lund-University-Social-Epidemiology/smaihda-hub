# Maintaining the hub

For whoever changes smaihda-hub, and for Johan. A user who wants an analysis reads `README.md` and `docs/user_guide.md` instead.

## How the parts fit together

![How the parts fit together: GitHub with the hub and the engine; route A, the hub project with the analysis chat, the build chat and the review chat; routes B and C without AI; the requester and the maintainer](../figures/hub_overview.svg)

The diagram is `docs/figures/hub_overview.svg`. A change of the roles, the kinds of chat or the routes updates it in the same commit (`docs/maintenance/release_checklist.md`, step 1).

## Three kinds of chat

Each runs in a project of Claude Code, the recommended environment, where `CLAUDE.md` holds the rules and each analysis and each review is a thread of its own (`docs/claude/setup_claude_code.md`), or in the hub project of claude.ai, the alternative for simpler use (`docs/claude/project_instructions.md` are its instructions). A review takes no part in the work it checks: it reads its prompt on `main` itself, checks every claim against the data, the clone and the files, and runs the analysis again from the locked specification. The person who starts a new chat says which kind it is and what to do. The chat reads its prompt itself from the repository and states in its first answer the version line of the prompt and the commit it read it at: compare them with the file on GitHub. Pasting the prompt is the fallback when the chat cannot reach GitHub, and the chat then states the version line of the pasted text.

| Chat | Does | May not |
|---|---|---|
| **Analysis** | Runs one analysis with the release in force and delivers its package (`docs/claude/analysis_guide.md`) | Change the toolkit, commit to either repository, compute a reported measure with code of its own |
| **Build** | Changes the toolkit on a branch `build/v<version>` and prepares a release (`docs/maintenance/build_prompt.md`) | Merge into `main`, create a tag or a release, delete a branch, change the visibility of a repository |
| **Review of a build** | Checks a build chat's report against the repository, in a chat that took no part in the build (`docs/maintenance/review_prompt.md`) | Build, push, or attach a repository with write access |
| **Review of an analysis** | Checks an analysis chat's report at the STOP of stage 1 and when the package is built, before it is delivered (in mode exceptions once, of both), against the data, the release of the analysis and its files, in a chat that took no part in the analysis (`docs/maintenance/analysis_review_prompt.md`) | Change or lock the specification, deliver, add a row to `claude/HUB_registry.md`, push, or install software without your consent in the chat |

## Starting a build chat

In a new chat of the hub project, write which kind of chat it is and give the task, for example:
```
This is a build chat for v<version>. Read the build prompt on main and confirm its version. Task: …
```
Attach the files that the task needs. The build chat reads `docs/maintenance/build_prompt.md` on `main` and states its version line and the commit of `main`. It attaches `smaihda-hub` with push access and works on `build/v<version>`. At STOP A it creates the branch and commits the task as given and the plan (`docs/releases/v<version>_task.md`, `_stop_a.md`), and nothing else, and names the commit. It stops for your approval at STOP A (the plan), at any stop the task names, and at STOP B (the report, committed as `docs/releases/v<version>_stop_b.md` in the checklist commit). A large release is built in packages, each with its own commits and its tests, which the build chat runs in its own session with the ESS stratum table; the golden job of GitHub Actions runs on the tested commit and on the tag. The build chat reads the open issues labelled `next-build` with the task.

## Starting a review chat

A review chat checks the plan of STOP A of every minor and major version, and of a patch where you decide so, and the report of STOP B of every release. When a build chat reaches STOP A or STOP B, start a new chat of the hub project with one line:
```
This is a review chat for STOP A of v<version>.
```
(or STOP B). The review chat reads `docs/maintenance/review_prompt.md` on `main`, or on the build's branch when the build changes it, and states its version line and commit. It reads the task, the plan or the report and the build log on the branch, so that nothing is attached or pasted. At STOP B it reads the golden job that GitHub Actions ran on the tested commit and runs itself only the three golden ESS tests and the tests that the diff touches; it does not repeat the full suite. The review chat explains its verdict to you in Swedish and ends with two texts: the reply that you paste into the build chat, since it has read access only, and the proposals for the next build, which it files as a `next-build` issue.

## Starting a review of an analysis

When an analysis chat reaches the STOP of stage 1, or has built its package (in mode exceptions, the first and only review), start a new chat of the hub project with this line:
```
This is a review chat for an analysis. Read the analysis review prompt on main and confirm its version.
```
The chat reads `docs/maintenance/analysis_review_prompt.md` on `main` and states its version line and commit. In a project of Claude Code the coordinator starts it as a thread with the folder of the delivery connected. Attach the report of the analysis chat and the files that it sent and named, gathered by `python -m hub.review_bundle`: at the STOP of stage 1 the request, the data file, the specification given to stage 1, the draft specification, the data report and any profile file; when the package is built the request, the data file, the package and the registry row (in mode exceptions, with the files of stage 1). The review comes before the package is delivered and before the row is added to `claude/HUB_registry.md`. The review chat explains its verdict to you and ends with two texts: the reply that you paste into the analysis chat, and the proposals for the next build, which it files as a `next-build` issue (or gives to you where it cannot file one).

## The order of a release

1. **STOP A.** The build chat commits the task and its plan on the branch and reports; a review chat checks the plan there (always for a minor or a major version); you approve it or change it.
2. **The stops of the task.** For example STOP S of v1.1.0, the Swedish report sheet.
3. **STOP B.** The build chat runs every test on the tested commit in its session while the golden job of GitHub Actions runs on the same commit, checks the tested commit (`python -m hub.manifest --tested <SHA>`), makes the records commit (the target of the release) and the checklist commit with the report of STOP B, opens a draft pull request that closes the `next-build` issues of the release ("Closes #n"), and reports.
4. **The review.** A review chat checks the report; you bring its verdict back to the build chat.
5. **The merge and the release.** You merge the pull request with a merge commit (the only merge the repository allows) and create the release on the target, following `docs/releases/v<version>_checklist.md`, made from `docs/maintenance/release_checklist.md`.
6. **"Release done".** You say so in the build chat, or in a new build chat that reads the build log first.
7. **The steps after the release.** The build chat checks the release with the GitHub API and a fresh clone, rewrites `claude/HUB_changelog.md` of the hub project, and, if `docs/claude/project_instructions.md` changed, asks you to paste it into the instructions of the hub project and checks the text.

## Where things are

- The build log: `docs/build_log.md`, the section of the current build chat, the current "Next step", and the list "Requests for later versions", open requests only.
- The history: `docs/history/` (the build log of v1.0.0, and the section of the build log of each later release, moved there at the start of the next build) and `docs/design/` (the design of v1.0.0, kept as it was).
- The settings of the repository on GitHub, its visibility and the rulesets: `docs/maintenance/github_settings.md`.
- The records of each release: `docs/releases/`, with the task as given, the plan of STOP A, the report of STOP B, the notes and the filled checklist.
- The diagram of the parts: `docs/figures/hub_overview.svg`.
- The changes of each version: `CHANGELOG.md`.

## A gap found in an analysis

A gap found in an analysis becomes a request, never a change made in the analysis. The analysis chat records it in its analysis log and describes it to you as the text of a GitHub issue. A build chat adds it to "Requests for later versions" of the build log, and builds it in a later release, with its tests: a patch when no golden value changes, or a minor version when it adds an option or a question (`docs/reproducing.md`).

## When something goes wrong

The common mistakes of a release and after it. Where the release checklist gives the fix, the row points to it.

| The mistake | How it shows | How it is fixed |
|---|---|---|
| Assets attached by hand | The workflow `release assets` finds an attached file that differs from the file at the target and stops | Delete the release and create it again from the same tag, attaching nothing (release checklist, "Creating the release") |
| `release assets` red on the notes | The workflow stops at its check of the notes: they differ from `docs/releases/v<version>_notes.md` at the target | Delete the release and create it again from the same tag with the whole notes file of the target, "Copy raw file" (release checklist, "Creating the release") |
| A merge by squash or rebase | The target, the tested commit or the commit of the engine is not in the history of `main`, and the check after the release fails | Turn squash and rebase merging off again (release checklist, "Merging the pull request"), do not tag, and ask a build chat to prepare a pull request that merges the branch into `main` with a merge commit |
| A wrong target commit | The tag is on another commit than the target of the checklist | Delete the release and the tag, and create the release again on the target of the checklist, with its full SHA checked (release checklist, "Creating the release") |
| The steps after the release forgotten | `claude/HUB_changelog.md` still names the earlier release, or the project instructions differ from the file at the tag | Say "release done" in the build chat, or in a new build chat that reads the build log first (release checklist, "After the release") |
| A build chat that ran out of context | The chat stops, or no longer knows the plan | Start a new build chat with the same task: it reads the task and the plan in `docs/releases/` and the "Next step" of the build log on the branch |
| A record of an earlier round in the tag | `python -m hub.manifest --tested` names `docs/releases/v<version>_checklist.md` or `docs/releases/v<version>_stop_b.md` in the tree of the tested commit, or the report of STOP B in the tag names another tested commit | The build chat makes the tested commit again from the head of the earlier round without the checklist and the report of STOP B, and makes the records and the checklist again (release checklist, "The three commits of a release") |
| A red golden job | The golden job of the workflow `tests` fails on a commit | The build chat reads its log and fixes the failure before the work goes on. A golden value that changes is a STOP for you, never an adjusted reference |
| A chat that read an older prompt | The version line or the commit that the chat states differs from the file on GitHub | Ask it to read the prompt again on `main`, or on the build's branch for a review, and to state its version. Paste the file only if the chat cannot reach GitHub |
| A review chat not allowed to install R | `bash setup.sh --check` reports R or lme4 missing, and the review may not install without your consent | Say yes in the chat to `bash setup.sh`, or let the review rely on the golden job of GitHub Actions, which runs the tests that need R |
| The lock refusing a word | The lock of the specification refuses it and names a word of the reports without its form (singular or plural) | The analysis chat writes the missing form in the specification and locks again. The words stand in the data report for the requester |
| A rerun of an older analysis refused for a missing plural | A specification locked with an earlier release gives the unit, the area, the period or a case without its plural | Lock a new specification with `rerun_of` and the plurals (`claude/HUB_changelog.md`, the known defects) |
| An analysis chat that stops in mode exceptions | The chat asks a question although the request chose stop at exceptions | It stops where the status of the data is unclear, a check fails or the data show a case that the request does not settle. Answer it. Section 7 of the request can give a rule for the case next time |
