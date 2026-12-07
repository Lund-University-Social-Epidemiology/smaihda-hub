# Setting up a project of Claude Code for the hub

For a person who runs the hub from a project of Claude Code of their own: the maintainer, or a requester. A project of Claude Code belongs to one user and cannot be shared with another, so each user creates one. Projects of Claude Code are in beta. The names of the settings below are those of its documentation (https://code.claude.com/docs/en/claude-projects), read on 2026-12-04; where a name has changed, the setting of the same purpose applies.

A project of Claude Code is the recommended environment of the hub, and a project of claude.ai the alternative for simpler use (the trial of 2026-12-07, the last section). Both use the same repository and the same rules: the project instructions (`docs/claude/project_instructions.md`) and `CLAUDE.md` share their section "Rules in every chat".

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
- **Environment**: the cloud environment of the threads (below). An analysis runs `bash setup.sh` in its clone, which installs the pinned Python packages and Chromium for Playwright, and R with lme4, poppler and the Carlito font where the environment lacks them.
- **Memory**: the memory of the project, which Claude writes itself as it works (an index `MEMORY.md` and its files). It holds how the work is done, never the details or the results of a single analysis, no value of the data and no analysis output (the rules of the project). You can read its files and delete any but the index there. Claude can read and write it only where memory is on in the settings of claude.ai.

## The cloud environment

Two steps, the first once for each user.
1. **Create the environment** at claude.ai/code: the environment selector under the message box, **New environment**, the tab **Cloud**. Name it `smaihda-hub`, and give it the repository `Lund-University-Social-Epidemiology/smaihda-hub` only (never the engine, which is its submodule). **Network access**: **Limited**, with **Allow package managers**, and in **Allowed domains** the three hosts of Playwright, `cdn.playwright.dev`, `playwright.download.prss.microsoft.com` and `playwright.azureedge.net`. No network secrets and no environment variables. As its **Setup script**:

   ```bash
   #!/bin/bash
   apt-get update -qq
   DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends r-base-core r-cran-lme4 poppler-utils fonts-crosextra-carlito
   ```

   The script runs once, in about five minutes, and its result is kept for later sessions; `setup.sh` of each clone then installs only the pinned Python packages and Chromium.
2. **Choose it for the project**: **Project settings > Environment**, the row **Cloud environment**. The same tab lists the repositories of the project ("Repositories in every thread"). A change reaches new threads only, and every thread of the project, a review thread among them, runs in it.

## What a thread starts with

Every thread starts with the project instructions, the memory of the project, the repository with its `CLAUDE.md`, and the files of the Context tab under `/mnt/project-files/`. It does not apply the file .claude/settings.json of a repository (hooks, permission rules, env); the hub has none and relies on none, since its rules are in `CLAUDE.md` and the project instructions. The files of the Context tab are copies: after each release, upload the new `HUB_changelog.md` with **Add context** and choose **Replace**. A build gives the path of the ESS stratum table, `/mnt/project-files/ESS_tabla_estratos_n_casos.csv`, in `SMAIHDA_ESS_TABLE`.

## Working in the project

Each analysis and each review runs in a thread of its own; the coordinator, the conversation of the project, starts them and keeps its own answers short. The durable state of the project is `HUB_registry.md`, `HUB_changelog.md` and the memory, which keeps how the work is done and never the details or the results of a single analysis. The thread of an analysis and the thread of its review are closed once the row of the analysis is added to the registry after a review that passed.

- **An analysis.** In the conversation of the project, write "This is an analysis." and attach the filled request, the data file and the files that describe it. The thread that the coordinator starts follows `CLAUDE.md` and the analysis guide of the tag in force. It gathers the files of its review with `python -m hub.review_bundle`. After the review of its package it writes `HUB_registry.md` with the new row as a file of the project; check in the Context tab that the project then holds one current registry. The header of the registry has thirteen columns (with Mode and Review, from v1.4.0); the rows of earlier releases keep their eleven cells.
- **Delivery.** The files of a thread reach the requester only through `/mnt/project-files/`. On the requester's explicit yes, which names this step, the thread stages the package in a folder of its own under `/mnt/project-files/`, writes it to `analyses/<ID>/` of the requester's connected folder, deletes the staged copy at once and confirms that it is gone, and records the step in the decisions file (the analysis guide, section 4). This is the only exception to the rule that no file of the project holds an analysis output.
- **A review** is a thread of the project, started by the coordinator with the folder of the delivery connected, after the analysis thread has sent its files. It took no part in the work: it reads its prompt on `main` itself, checks every claim against the data, the clone and the files, and runs the analysis again from the locked specification; it may read the requester's own messages in the thread of the analysis to verify the decisions of the requester. It asks before `bash setup.sh`, which installs software in its session. One line starts the review of a build ("This is a review chat for STOP A of v<version>."): the thread reads the review prompt and the task, the plan or the report and the build log on the build's branch itself. A review ends with two texts, the reply for the thread it reviews and the proposals for the next build, which it files as a `next-build` issue (`CLAUDE.md`, "Rules in every chat").
- **A build**, for the maintainer only: write "This is a build chat for v<version>." with the task, as the task of a thread. The thread reads the build prompt of `main` itself, states its version line and the commit it read it at, and commits only on `build/v<version>`, the task, the plan of STOP A and the report of STOP B among its commits. It tests each package in its own session with the ESS stratum table, and the golden job runs on GitHub on the tested commit and on the tag.
- **After a release**, on the maintainer's request, the coordinator pastes `docs/claude/project_instructions.md` of the new tag into **Memory > Project instructions**, and the maintainer uploads the new `HUB_changelog.md` with **Add context** and **Replace**.

## The trial of 2026-12-07

The maintainer ran analyses and their reviews in a project of Claude Code beside the hub project of claude.ai. The project of Claude Code was clearly smoother and faster, above all with several analyses at the same time, and it is the recommended environment from v1.6.0; a project of claude.ai remains the alternative for simpler use. What differed is in the build log of v1.6.0: the threads ran in the environment `Default` until `smaihda-hub` was chosen for the project, so that the first sessions installed R; files reach the requester only through `/mnt/project-files/` (Delivery, above); and a review in a thread of the project, which took no part in the work, gave the independence that a separate session was meant to give.
