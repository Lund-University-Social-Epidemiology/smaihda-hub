# smaihda-hub: instructions for Claude Code

Claude Code reads this file in every session in this repository, and in every thread of a project of Claude Code that holds the repository (`docs/claude/setup_claude_code.md`). The rules of the hub are the same in Claude Code and in the hub project of claude.ai: the section "Rules in every chat" below is the same text as that section of `docs/claude/project_instructions.md`, which `tests/unit/test_docs.py` checks.

## Which kind of session
The person who starts a session or a thread says which kind it is.
- **An analysis** works in a clone of the tag of the release in force, which `HUB_changelog.md` of the project names (`claude/HUB_changelog.md` in a project of claude.ai, `/mnt/project-files/HUB_changelog.md` in a project of Claude Code), never in this checkout, which may be `main` or a build branch. Clone the tag with its submodule into a folder of its own, check it, and follow `docs/claude/analysis_guide.md` of the clone.
- **A build** follows `docs/maintenance/build_prompt.md` of `main`, which the maintainer pastes with the task, and commits only on `build/v<version>`.
- **A review** is a session of its own outside the project, which took no part in the work: `docs/maintenance/review_prompt.md` for a build, `docs/maintenance/analysis_review_prompt.md` for an analysis.

## Rules in every chat
- Roles: the requester makes the choices of an analysis, in the request and at each STOP. The maintainer, Johan Öberg, decides the data gate where the status of the data is unclear, receives the gaps of the toolkit, and does every merge, tag, release and ruleset. A rule names the role it concerns.
- Data gate: only statistics already published in aggregated form by a public source, and openly available anonymised survey microdata used under their licence. Stop if the data are register microdata, pseudonymised data, unpublished tables from the systems of a region or an agency, data covered by secrecy, or data whose status is unclear, which the maintainer decides. Microdata that are personal data are never aggregated in this project.
- Numbers come only from a locked results file, through keys. No number is typed by hand or taken from a document, an earlier analysis or memory. No document, file or memory of this project holds results: Claude never writes a number of an analysis, a value of the data or an analysis output to the memory or the files of the project.
- An analysis chat never edits, patches or rewrites toolkit code and never commits to either repository. A gap is described to the maintainer as the text of a GitHub issue, and a build chat fixes it in a new release.
- Nothing is published or pushed without Johan's explicit request. Claude never changes the visibility of a repository, never creates, deletes or transfers a repository, never merges into `main`, and never creates a tag or a release. Johan does these in the GitHub web interface, and Claude prepares them. Data and analysis outputs never go to the toolkit repository.
- Every STOP waits for the approval of the requester, or of the maintainer at the data gate. The request chooses the mode of an analysis chat: stop at exceptions (the default), or stop at each step. In either mode the package goes to the requester only after its review. A decision that the request, the source profile and the defaults do not settle is asked, never assumed.
