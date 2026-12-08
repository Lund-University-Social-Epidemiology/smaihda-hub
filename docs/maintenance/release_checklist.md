> How the chats, the stops and a release fit together: `docs/maintenance/README.md`.

# Release checklist

The procedure of a release of smaihda-hub, without the values of any release. Claude prepares a release in a build chat (`docs/maintenance/build_prompt.md`), a review chat checks it (`docs/maintenance/review_prompt.md`), and Johan performs it in the GitHub web interface: every merge into `main`, every tag, every release, every deletion of a branch and every change of visibility. Claude checks the release afterwards. Generalised in v1.0.1 from the checklist of v1.0.0, which is kept filled in as `docs/releases/v1.0.0_checklist.md`.

Each release `v<version>` has its records in `docs/releases/`: the task as given `v<version>_task.md`, the plan of STOP A `v<version>_stop_a.md` and the report of STOP B `v<version>_stop_b.md` (from v1.5.0, item j: the stops of a build are committed on its branch), the notes `v<version>_notes.md`, which hold the notes and nothing else, and the filled checklist `v<version>_checklist.md`, made from the template below. They stay outside `MANIFEST.sha256` (`hub/manifest.py`, `RECORD_PREFIXES`), as `TEST_REPORT.md` and `docs/build_log.md` do (`RECORDS`), so that `main` stays valid against the manifest after each release.

## The three commits of a release

On the branch `build/v<version>`:

1. **The tested commit**, the last change to the toolkit. `KEYS.md` regenerated (`python -m hub.catalogue > KEYS.md`), `MANIFEST.sha256` regenerated (`python -m hub.manifest --write`) and checked (`python -m hub.manifest --check`, 0 problems), `CHANGELOG.md` with the entry of the version and the date of this commit (a tested commit made again after a review updates the date of its entry), `VERSION`, `CITATION.cff` and `.zenodo.json` with the version. It is pushed, and while it is the head of the branch the golden job of GitHub Actions is dispatched on the branch (`workflow_dispatch` of the workflow `tests`); its `head_sha` must be the tested commit, and its result is read from the log of the job (from v1.4.0, E1 of the review of v1.3.0). At the same time every test is run on it locally with the ESS stratum table and a clean working tree: `python3 tests/run_tests.py all --out <work folder> --report <path outside the repository>`. Every test must pass, and none may be skipped. Then `python -m hub.manifest --tested <tested commit>` must give 0 problems: the tree holds no filled checklist and no report of STOP B of its own version, and the `CHANGELOG.md` entry carries the committer date of the commit in its own time zone (from v1.5.0, item f). A tested commit made again after a review starts from the head of the earlier round and leaves out its checklist and its report of STOP B; `python -m hub.manifest --tested` finds either. The check names the tested commit and is never run on HEAD, which on the tag is the target and on `main` the merge commit. The diagram `docs/figures/hub_overview.svg` still matches the documents: a change of the roles, the kinds of chat or the routes updates it in the same commit. The stress test runs in the golden job; the local run may leave it out with `--no-stress` only when the diff from the release in force touches neither the report sheet, the figures nor the tables, and `TEST_REPORT.md` then says where it ran (E5).
2. **The records commit, the target of the release.** It adds `TEST_REPORT.md` of the local run, the notes `docs/releases/v<version>_notes.md` (with no placeholder) and the build log, and nothing else (`git diff --name-only <tested commit> <target>`). These records are outside `MANIFEST.sha256` and read by no test, so the golden job of the tested commit holds for the target; the golden job on the tag after the release is the last check.
3. **The checklist commit, the head of the branch.** It adds `docs/releases/v<version>_checklist.md` from the template below, the report of STOP B `docs/releases/v<version>_stop_b.md` and the build log, and nothing else. A draft pull request is opened from the branch into `main` (through the REST API: `gh api repos/<repo>/pulls -f title=... -f head=build/v<version> -f base=main -F draft=true`).

The report of STOP B names the tested commit and the target, and the build chat names the head in the chat. Johan starts a review chat with one line ("This is a review chat for STOP B of v<version>"), which reads `docs/maintenance/review_prompt.md` and the report on the branch, and releases after its verdict.

## Merging the pull request

Use **Create a merge commit**. Never squash or rebase: both make new commits, so that the target, the tested commit and the commit of the engine that the submodule pins would not be in the history of `main`. The tag is created on the target, never on the merge commit.

From v1.4.0 the repository allows only merge commits. Once, in the GitHub web interface: Settings, General, Pull Requests: "Allow merge commits" ticked, "Allow squash merging" and "Allow rebase merging" not ticked. Claude checks the setting after each release with the API (`allow_squash_merge` and `allow_rebase_merge` false). The other settings of the repository, its visibility and the rulesets that wait until it is public, are in `docs/maintenance/github_settings.md`.

## Creating the release

Releases, Draft a new release. Choose a tag: type the tag and choose "Create new tag on publish". Target: open the menu, choose Recent commits and pick the commit of the checklist; check its full SHA before publishing. The title of the checklist. The notes: the whole content of `docs/releases/v<version>_notes.md` at the target ("Copy raw file"), and nothing else; never the checklist. Attach nothing: from v1.4.0 the workflow `release assets` (`.github/workflows/release_assets.yml`) starts when the release is published, checks that its notes equal the notes file of the tagged commit, line endings aside, and attaches `MANIFEST.sha256`, `KEYS.md` and `TEST_REPORT.md` of that commit; a file already attached is compared byte for byte and never replaced. "Set as the latest release" ticked, "Set as a pre-release" not ticked.

The workflow has the permission `contents: write`, which no other workflow of the repository has. It is started only by a published release, uses no action but the checkout action of GitHub (actions/checkout), pinned to a full commit SHA, and never pushes or tags; `tests/unit/test_workflows.py` checks these lines. Until the repository has rulesets (`docs/maintenance/github_settings.md`), they are what keeps its token from `main` and the tags.

A release published with the wrong notes or attachments is deleted and created again from the same tag; a release created from an existing tag keeps the commit of the tag. For a repository archived on Zenodo, the release is replaced before Zenodo archives it.

A change to the engine `smaihda` is a release of the engine, prepared in a build chat that first asks for push access to `smaihda`, and pinned in the hub by a release of the hub. The releases of the engine v1.9.0 and v1.10.0 are recorded in `docs/releases/v1.0.0_checklist.md`.

## After the release

Johan reports "release done" in the build chat, or in a new build chat that reads the build log first. Claude checks with the GitHub API and a fresh clone, and the next build chat records the checks in its section of the build log:
- the tag is on the target of the checklist;
- `main` contains the target through a merge commit (its parents, and `git merge-base --is-ancestor`);
- the submodule `engine/` on `main` is the pinned commit;
- the workflow `release assets` passed on the release, its `head_sha` the target: the release notes equal the notes file at the target, line endings aside, and the three attachments are those of the target (Claude also reads the SHA-256 of the three attachments against the checklist);
- the golden job on the tag passed;
- squash and rebase merging are still turned off;
- the `next-build` issues that the pull request named with "Closes #n" are closed, and the issues that the release deferred are open (from v1.6.0, D16);
- the repository is still private, unless Johan has decided otherwise;
- a fresh clone of the tag with its submodule (`git clone --branch v<version> --depth 1 --recurse-submodules --shallow-submodules`) passes `python -m hub.manifest --check`.

Then Claude rewrites `claude/HUB_changelog.md` of the hub project with the Projects tool, under about 40 lines: the release in force first (tag, full commit, engine tag and commit, release date, the link of the release), the known defects that an analysis chat must know, one line each, or "none", and every earlier release in one line (tag, date, short commit, one sentence). No defaults, test lists, hashes or file lists: they are in the repository at the tag. If `docs/claude/project_instructions.md` changed in the release, Johan pastes it into the instructions of the hub project, and Claude checks that the pasted text equals the file. Johan deletes the build branch.

## Template of `docs/releases/v<version>_checklist.md`

```
# Release checklist: smaihda-hub v<version>

Filled in by Claude on <date> (build chat <n>) from docs/maintenance/release_checklist.md, after the run of every
test and the golden job below.

| Field | Value |
|---|---|
| Tag | `v<version>` |
| Target commit | `<full SHA of the records commit>` ("<its message>"). It differs from the tested commit `<full SHA>` only in `TEST_REPORT.md`, `docs/releases/v<version>_notes.md` and `docs/build_log.md` (`git diff --name-only`). It is not the head of `build/v<version>`, which adds this checklist, the report of STOP B and the build log |
| Title | `smaihda-hub v<version>` |
| Set as latest | Yes |
| Pre-release | No |
| Attachments | `MANIFEST.sha256`, `KEYS.md`, `TEST_REPORT.md` of the target commit (SHA-256 below), attached by the workflow release assets |
| Notes | The whole content of `docs/releases/v<version>_notes.md` at the target commit, and nothing else |
| Tests | <n> of <n> passed from the tested commit with the ESS stratum table (`TEST_REPORT.md`) |
| Golden run | GitHub Actions run <id> on the tested commit (its `head_sha`): <result> |
| Engine | smaihda `v<engine version>`, commit `<full SHA>`, the submodule `engine/` |

SHA-256 of the attachments and the notes at the target commit:

    <sha256>  MANIFEST.sha256
    <sha256>  KEYS.md
    <sha256>  TEST_REPORT.md
    <sha256>  docs/releases/v<version>_notes.md

## Steps for Johan

1. Pull request: open <link of the draft pull request>. Click Ready for review, choose Create a merge commit from
   the arrow (never squash or rebase), then Merge pull request and Confirm merge.
2. Releases, Draft a new release: tag `v<version>`, Create new tag on publish; target: Recent commits, the commit
   whose SHA begins `<short SHA of the target>` (not the branch, not main); title `smaihda-hub v<version>`; notes:
   Copy raw file of <link of the notes at the target>; attach nothing (the workflow release assets attaches the three
   files); Set as the latest release ticked, pre-release not ticked; check the full SHA of the target; Publish release.
3. Wait until the workflow release assets and the golden job on the tag are green under Actions. If release assets
   fails on the notes, delete the release and create it again from the same tag.
4. If `docs/claude/project_instructions.md` changed in the release: paste its whole content at the tag (Copy raw file
   of <link of the file at the tag>) into the instructions of the hub project of claude.ai, in place of the old
   text; the build chat checks the pasted text against the file.
5. Tell the build chat "release done".
6. Delete the branch `build/v<version>` (Branches, the bin icon on its row).
```
