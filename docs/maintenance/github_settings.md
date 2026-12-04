> How the chats, the stops and a release fit together: `docs/maintenance/README.md`.

# The settings of the repository on GitHub

The settings of `Lund-University-Social-Epidemiology/smaihda-hub` that Johan sets in the GitHub web interface, and when. Claude prepares them and checks them with the API; it never changes them (decided by Johan, 2026-12-04, at STOP A of v1.4.0).

## Visibility

The repository stays private. Johan alone decides when it becomes public, and that is not before the waiting-time study of specialised care is submitted. Claude never changes the visibility of a repository, and never creates, deletes or transfers one. After each release Claude checks with the API that the repository is still private, unless Johan has decided otherwise.

## Merging

Only merge commits, set now (from v1.4.0). Settings, General, Pull Requests:
- "Allow merge commits": ticked;
- "Allow squash merging": not ticked;
- "Allow rebase merging": not ticked.

A squash or a rebase would make new commits, so that the target of a release, its tested commit and the commit of the engine that the submodule pins would not be in the history of `main` (`docs/maintenance/release_checklist.md`). Claude checks after each release that `allow_squash_merge` and `allow_rebase_merge` are false.

## Rulesets, when the repository is public

GitHub gives no rulesets and no branch protection to a private repository of an organisation on GitHub Free: the API answers "Upgrade to GitHub Pro or make this repository public" (checked on 2026-12-04). The rulesets below are therefore set when the repository has become public, or if the organisation moves to a paid plan. Until then the rules of the chats are text: the instructions of the hub project and the documents of this repository.

Settings, Rules, Rulesets:

1. **New branch ruleset**, name `main`.
   - Enforcement status: Active.
   - Bypass list: empty. No role, team or app may bypass it, GitHub Actions included.
   - Target branches: Include default branch.
   - Rules: Restrict deletions; Block force pushes; Require a pull request before merging, with 0 required approvals (Johan merges his own pull requests) and the allowed merge method Merge only; Require status checks to pass, with the check `fast` of the workflow `tests`.
2. **New tag ruleset**, name `release tags`.
   - Enforcement status: Active.
   - Bypass list: Repository admin only, so that Johan can create the tag of a release when he publishes it. No app, GitHub Actions included.
   - Target tags: Include by pattern `v*`.
   - Rules: Restrict creations; Restrict updates; Restrict deletions; Block force pushes.

Both rulesets hold two conditions for the workflow `release assets` (`.github/workflows/release_assets.yml`), whose token has `contents: write`: no bypass for GitHub Actions, in either bypass list, and no trigger of that workflow but a published release, which `tests/unit/test_workflows.py` checks in the file. Until the rulesets are set, the second condition, with the pinned checkout and the absence of any push or tag in the workflow, is the whole protection of `main` and the tags from that token.

After setting them, Johan tells a build chat, which reads them with the API (`gh api repos/Lund-University-Social-Epidemiology/smaihda-hub/rulesets`) and checks each rule and each bypass list against this page.
