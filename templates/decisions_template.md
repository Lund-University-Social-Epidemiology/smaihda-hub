# Decisions taken in the chat: <ID>

The decisions of the analysis chat that the specification and the run do not record by themselves, each with its source (USER, ESS, METHOD, PROFILE, DEFAULT) and each check with its result. No result of the analysis: a number appears only where it is a count of the source file, a SHA-256, a date or a version. Fill in the rows that apply, add others in the same form, and give the file to the run with `--decisions <file>` (`docs/claude/analysis_guide.md`, section 4, "The stages"). The run places it below the table of the analysis log before the package is built.

| Step | Decision (source) | Check and result |
|---|---|---|
| Clone | The release in force of `claude/HUB_changelog.md`: tag, hub commit and engine commit (USER) | Commits equal to the changelog; `python -m hub.manifest --check`: 0 problems |
| Request | The filled request (`templates/request_template.docx`), with the date of the intake as the date of the ID (USER) | Every field of sections 2 to 6 answered or asked |
| Files that describe the data | The data file and the files that describe it (metadata, the publisher's handbook, the file of missing reporting), by name (USER) | SHA-256 of each file |
| Data gate | Source, dataset or URL, extract date, legal status, licence (USER) | Published aggregated statistics or open anonymised survey microdata; the licence allows the use |
| Profile | A profile of `profiles/`, or a profile file drafted in the chat with a source for each code (PROFILE, USER) | The schema of `hub/profile.py` passed; SHA-256 locked with the specification |
| Codes | The codes of the profile and their meaning (PROFILE); a profile of `profiles/` that states them with their source settles them | Cells by code in the data report |
| Units outside the grid | `outcomes[].outside_grid` with its meaning and source, or none (USER) | n and cases from the draft of stage 1 |
| Periods | The periods of the analysis against those of the source, pooled (USER) | The period count test of the data report |
| Known breaks | `source.breaks`: each break with its areas, first period, event and source (USER) | Listed in the data report beside the anomaly flags |
| Data observations | What the data report shows (masked and missing cells, flags, shares by area and period), in words, without a measure of the analysis | Asked of Johan where an answer is needed |
| Left-out area-periods | `exclude_area_periods`: only on Johan's explicit decision in the chat, each with its reason and source (USER) | Reconciliation: published = analysed + masked + outside the grid + left out |
| Status | `status`: preliminary or final, as Johan decided; the commented line of the draft written without its `#` (USER) | Locked with the specification; the analysis log gives USER |
| Rerun | `rerun_of`: the SHA-256 of the specification, the release, the date and the run number of the delivery replaced, and what changed (USER) | The package is `<ID>_r<n>_package.zip` |
| Gaps | Each gap of the toolkit, described as the text of a GitHub issue (`docs/claude/analysis_guide.md`, section 7, "A gap") | Recorded, not worked around |
| Delivery | The package and the registry row sent for review (USER) | `MANIFEST.sha256` of the package written; the registry row copied after the review |
