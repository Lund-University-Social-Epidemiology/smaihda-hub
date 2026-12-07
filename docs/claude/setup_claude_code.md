# Setting up a project of Claude Code for the hub

For a person who runs the hub from a project of Claude Code of their own: the maintainer, or a requester. A project of Claude Code belongs to one user and cannot be shared with another, so each user creates one. Projects of Claude Code are in beta. The names of the settings below are those of its documentation (https://code.claude.com/docs/en/claude-projects), read on 2026-12-04; where a name has changed, the setting of the same purpose applies.

The hub project of claude.ai keeps working until the maintainer has tried a project of Claude Code (the last section). Both use the same repository and the same rules: the project instructions (`docs/claude/project_instructions.md`) and `CLAUDE.md` share their section "Rules in every chat".

## What you need

- A plan that gives Claude Code and its projects.
- A GitHub account connected to Claude with access to `Lund-University-Social-Epidemiology/smaihda-hub`, which is private until the maintainer decides otherwise (ask him for access), and the Claude GitHub App installed on the organisation, which an owner of the organisation does.
- From the maintainer: `HUB_changelog.md`, which names the release in force and which he rewrites after each release, and the header of `HUB_registry.md`, the registry of the analyses delivered in your project.

## Create the project

1. At claude.ai/code, or in the Code tab of the desktop app, choose **Projects** in the left sidebar (or under **More**), then **New project**.
2. In the dialog:
   - **Name**: for example "SMAIHDA analysis hub".
   - **What do you want to work on?**: "Run S-MAIHDA analyses with smaihda-hub and deliver their packages."
   - **Context**: the repository `Lund-University-Social-Epidemiology/smaihda-hub`, and the files `HUB_changelog.md` and `HUB_registry.md`. The maintainer also adds the ESS stratum table (`ESS_tabla_estratos_n_casos.csv`), which only a build uses, and the preprints with their supplements and Merlo, Wagner and Leckie 2019, for reading. Never a data file of an analysis, a package or another analysis output.
   - **Project coordinator**: on.
3. **Create project**.

## Settings

Open **Project settings** with the gear in the header of the project.
- **Memory > Project instructions**: paste `docs/claude/project_instructions.md` of the release in force. A project of Claude Code takes up to 16,000 characters there, and `tests/unit/test_docs.py` keeps the file within that limit.
- **General > Coordinator**: Claude Sonnet 5.5. **General > Threads**: Claude Opus 5.5, effort high (the maintainer, STOP A of v1.4.0). A review session (below) also uses Claude Opus 5.5 at effort high.
- **Environment**: the cloud environment of the threads. An analysis runs `bash setup.sh` in its clone, which installs R with lme4, the pinned Python packages, Chromium for Playwright and the Carlito font. If the environment refuses a download, it needs network access to that source, set in the environment.
- **Memory**: the memory of the project, which Claude writes itself as it works (an index `MEMORY.md` and its files). It holds no result of an analysis, no value of the data and no analysis output (the rules of the project). You can read its files and delete any but the index there. Claude can read and write it only where memory is on in the settings of claude.ai.

## What a thread starts with

Every thread starts with the project instructions, the memory of the project, the repository with its `CLAUDE.md`, and the files of the Context tab under `/mnt/project-files/`. It does not apply the file .claude/settings.json of a repository (hooks, permission rules, env); the hub has none and relies on none, since its rules are in `CLAUDE.md` and the project instructions. The files of the Context tab are copies: after each release, upload the new `HUB_changelog.md` with **Add context** and choose **Replace**. A build gives the path of the ESS stratum table, `/mnt/project-files/ESS_tabla_estratos_n_casos.csv`, in `SMAIHDA_ESS_TABLE`.

## Working in the project

- **An analysis.** In the conversation of the project, write "This is an analysis." and attach the filled request, the data file and the files that describe it. The thread that the coordinator starts follows `CLAUDE.md` and the analysis guide of the tag in force. After the review of its package it writes `HUB_registry.md` with the new row as a file of the project; check in the Context tab that the project then holds one current registry.
- **A build**, for the maintainer only: write "This is a build chat for v<version>." with the task, as the task of a thread. The thread reads the build prompt of `main` itself, states its version line and the commit it read it at, and commits only on `build/v<version>`, the task, the plan of STOP A and the report of STOP B among its commits.
- **A review** is not a thread. Start a session of its own at claude.ai/code with the repository, outside the project, so that it starts with neither the memory nor the threads of the project. One line starts the review of a build ("This is a review chat for STOP A of v<version>."): the session reads the review prompt and the task, the plan or the report and the build log on the build's branch itself. A review of an analysis reads `docs/maintenance/analysis_review_prompt.md` of `main` itself, and gets the files that the analysis chat sent as attachments, with the changelog and the registry when it needs them. A prompt is pasted only where the session cannot reach GitHub.

## Before the project is relied on

The maintainer runs one analysis in a project of Claude Code beside the hub project of claude.ai, has it reviewed, and records in the build log what differed (how the registry is updated in the Context tab among it). Until then the hub project of claude.ai is the one in use, and this guide is changed by a build where the trial shows it wrong.
