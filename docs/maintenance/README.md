# Maintaining the hub

For whoever changes smaihda-hub, and for Johan. A user who wants an analysis reads `README.md` and `docs/user_guide.md` instead.

## Three kinds of chat

Each runs in the hub project (`docs/claude/project_instructions.md` are its instructions), or in a project of Claude Code, where `CLAUDE.md` holds the same rules and a review is a session of its own outside the project (`docs/claude/setup_claude_code.md`). The person who starts a new chat says which kind it is.

| Chat | Does | May not |
|---|---|---|
| **Analysis** | Runs one analysis with the release in force and delivers its package (`docs/claude/analysis_guide.md`) | Change the toolkit, commit to either repository, compute a reported measure with code of its own |
| **Build** | Changes the toolkit on a branch `build/v<version>` and prepares a release (`docs/maintenance/build_prompt.md`) | Merge into `main`, create a tag or a release, delete a branch, change the visibility of a repository |
| **Review of a build** | Checks a build chat's report against the repository, in a chat that took no part in the build (`docs/maintenance/review_prompt.md`) | Build, push, or attach a repository with write access |
| **Review of an analysis** | Checks an analysis chat's report at the STOP of stage 1 and when the package is built, before it is delivered (in mode exceptions once, of both), against the data, the release of the analysis and its files, in a chat that took no part in the analysis (`docs/maintenance/analysis_review_prompt.md`) | Change or lock the specification, deliver, add a row to `claude/HUB_registry.md`, push, or install software without your consent in the chat |

## Starting a build chat

Open `docs/maintenance/build_prompt.md` on `main` in GitHub and use "Copy raw file". In a new chat of the hub project, paste it as the first message, with the task (what to build or change) attached as a file, and this line above the pasted prompt:
```
The task is the attached task_v<version>.md.
```
The build chat attaches `smaihda-hub` with push access, works on `build/v<version>`, and stops for your approval at STOP A (the plan), at any stop the task names, and at STOP B (the report). A large release is built in packages, each with its own commits, its tests and a golden job on its last commit.

## Starting a review chat

A review chat checks the plan of STOP A of every minor and major version, and of a patch where you decide so, and the report of STOP B of every release. When a build chat reaches STOP A or STOP B, open `docs/maintenance/review_prompt.md` (on `main`, or on the build's branch when the build changes it) and copy it. In a new chat of the hub project, paste it as the first message, then the build chat's report, with this line above them (STOP A or STOP B):
```
This is a review chat. The review prompt and the report of STOP B of the build chat follow.
```
At STOP B the review reads the golden job that GitHub Actions ran on the tested commit and runs itself only the three golden ESS tests and the tests that the diff touches; it does not repeat the full suite.
The review chat explains its verdict to you in Swedish and drafts the reply that you paste into the build chat.

## Starting a review of an analysis

When an analysis chat reaches the STOP of stage 1, or has built its package (in mode exceptions, the first and only review), open `docs/maintenance/analysis_review_prompt.md` on `main` and copy it. In a new chat of the hub project, paste it as the first message, then the analysis chat's report, with this line above them:
```
This is a review chat for an analysis. The analysis review prompt and the report of the analysis chat follow.
```
Attach the files that the analysis chat sent and named in its report: at the STOP of stage 1 the request, the data file, the specification given to stage 1, the draft specification, the data report and any profile file; when the package is built the request, the data file, the package and the registry row (in mode exceptions, with the files of stage 1). The review comes before the package is delivered and before the row is added to `claude/HUB_registry.md`. The review chat explains its verdict to you and drafts the reply that you paste into the analysis chat.

## The order of a release

1. **STOP A.** The build chat reports its plan; a review chat checks it (always for a minor or a major version); you approve it or change it.
2. **The stops of the task.** For example STOP S of v1.1.0, the Swedish report sheet.
3. **STOP B.** The build chat runs every test on the tested commit while the golden job of GitHub Actions runs on the same commit, makes the records commit (the target of the release) and the checklist commit, opens a draft pull request, and reports.
4. **The review.** A review chat checks the report; you bring its verdict back to the build chat.
5. **The merge and the release.** You merge the pull request with a merge commit (the only merge the repository allows) and create the release on the target, following `docs/releases/v<version>_checklist.md`, made from `docs/maintenance/release_checklist.md`.
6. **"Release done".** You say so in the build chat, or in a new build chat that reads the build log first.
7. **The steps after the release.** The build chat checks the release with the GitHub API and a fresh clone, rewrites `claude/HUB_changelog.md` of the hub project, and, if `docs/claude/project_instructions.md` changed, asks you to paste it into the instructions of the hub project and checks the text.

## Where things are

- The build log: `docs/build_log.md`, the section of the current build chat, the current "Next step", and the list "Requests for later versions", open requests only.
- The history: `docs/history/` (the build log of v1.0.0, and the section of the build log of each later release, moved there at the start of the next build) and `docs/design/` (the design of v1.0.0, kept as it was).
- The settings of the repository on GitHub, its visibility and the rulesets: `docs/maintenance/github_settings.md`.
- The notes and filled checklist of each release: `docs/releases/`.
- The changes of each version: `CHANGELOG.md`.

## A gap found in an analysis

A gap found in an analysis becomes a request, never a change made in the analysis. The analysis chat records it in its analysis log and describes it to you as the text of a GitHub issue. A build chat adds it to "Requests for later versions" of the build log, and builds it in a later release, with its tests: a patch when no golden value changes, or a minor version when it adds an option or a question (`docs/reproducing.md`).
