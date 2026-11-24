# SMAIHDA analysis request

Fill in what you know, then attach this file and the data file to a new analysis chat in the hub project. Leave a field empty if you are unsure: the analysis chat proposes a value, or asks you, before it locks the specification. The defaults are listed in `docs/how_the_hub_works.md` ("Defaults of the specification").

## 1. The analysis
- Short name (a few words, used in the analysis ID with the date of this request):
- Preliminary or final (a preliminary analysis waits for an answer of the publisher, or will be run again):
- A rerun of an earlier analysis? Its ID and the delivery it replaces:
- Purpose (monitoring, manuscript, teaching, other):
- Level: standard | publication (publication adds the random-effects and bootstrap comparisons, the full set of figures and the Stata validation kit)
- Language of the report sheet: English | Swedish (the full report and the data report are always in English)

## 2. The data
- Publisher and name of the table or dataset:
- URL:
- Extract date:
- Type: published aggregated statistics | open survey microdata
- The data file: CSV or Excel, as published. A table of counts has one row per area, stratum (and period), or the publisher's own layout. Survey microdata have one row per person. The analysis chat reads the file with an existing source profile, or drafts a new one with you.
- Licence (for example CC0), and whether it allows the file to be shared:
- Codes for masked or missing cells, and what they mean (for example "X" masked, "--" not reported). Not needed for an export of Socialstyrelsen's statistical database: its profile states the codes with their source:
- Does the source also publish totals (all areas, all ages, both sexes)? yes | no | do not know
- Known breaks in the reporting (a new record system, changed definitions), each with the areas, the first month or year and a source; the analysis chat records them in `source.breaks`:
- Area-periods that should be left out, each with the reason and a source (left out only on your decision in the analysis chat):

## 3. Outcomes
Copy the block for each outcome. Outcomes are analysed separately.

**Outcome 1**
- Name:
- Short code (2 to 3 letters):
- What counts as a case (the numerator):
- The denominator:
- Rows of the file that belong to this outcome, if the file holds several:
- Is a higher share worse? yes | no. If no, which unfavourable share should be analysed instead? (For example waits over 90 days, instead of the published share completed within 90 days.)
- A case in words, singular and plural (for example long wait, long waits):
- Target or benchmark, if any: value (%), source, and whether it is stated for the analysed share or the published share (for example "at least 80% within 90 days"):

## 4. Areas and strata
- The area in the file (column) and in words, singular and plural (region, regions; municipality, municipalities):
- Areas to include: all | the list:
- Sociodemographic dimensions in order, each with its categories in order (for example sex: women, men; age: 0–17, 18–64, 65+):
- What the counts are, in words, singular and plural (for example patient, patients; contact, contacts):
- For a Swedish report sheet, the same words in Swedish: the area (singular, plural), the name and the case of each outcome (singular, plural), each dimension and its categories, the counts (singular, plural), the period (singular, plural), and the title, definition and note of section 7 if given (for example region, regioner; Första besök; lång väntetid, långa väntetider; kön: kvinnor, män; kontakt, kontakter; månad, månader):

## 5. Period
- The months or years to include (the data file should hold only these):
- The period in words, singular and plural (month, months):

The periods are pooled into one analysis. For one analysis per period, make one request per period.

## 6. Choices with a default
Keep a default unless you have a reason to change it.
- Strata smaller than 10 are left out of the measures that give every stratum the same weight (`minn`): keep 10 | other:
- Strata smaller than 30 are not drawn in the figures and on the report sheet (`small_stratum`): keep 30 | other:
- Masked cells: the main analysis leaves them out, and the sensitivity analyses H2 to H6 test that choice: keep | other:
- Bootstrap: 2,000 replicates, seed 2026: keep | other:
- High-risk strata: a share at or above the overall share (the only option)
- More than 25 areas, 12 strata or 2 outcomes: show all | merge categories | separate analyses for groups of areas:

## 7. Optional details
- Title of the reports:
- One sentence that defines a case:
- A note on the unit and the source, for the reports:
- Numbers the text may state as fixed (for example a statutory limit of 90 days):
- Three example areas, from low to high, for Figure 2 and Table 3:
- The order of categories in the figures:
- A group of areas to colour in the figures:
- The dimension of the pair of most evident modifications (default: the first dimension with two categories):
- Weights (survey microdata only):
- Further sensitivity analyses, each as a change of the numerator and the denominator:
- Questions beyond the six of the ESS preprint, each with the measure that answers it:
- What the hub should know about the source (definitions, exclusions, answers from the publisher):

## What the hub does not do
The analysis chat stops and asks if a request needs one of these:
- reports in another language than English, or a full report in Swedish (the report sheet can be Swedish);
- an outcome where a higher share is not worse, unless an unfavourable share is analysed instead (an outcome that is a choice rather than a judgement is still worded so that a higher share is worse, and the chat tells you so);
- fewer than two areas;
- several periods analysed separately in one request;
- a main handling of masked cells other than leaving them out.

Shares near 100% are analysed, but the reports do not treat the ceiling of the scale.
