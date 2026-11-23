# SMAIHDA analysis request

Paste into a new chat in the hub project, fill in what you know and attach the data. An empty field means: the hub proposes it in the draft specification at the STOP after stage 1. Defaults are in `docs/how_the_hub_works.md` (section "Defaults of the specification"); the fields of the specification are in `templates/spec_template.yaml`.

## Purpose and level
- Purpose (monitoring, manuscript, teaching, a check of a published figure):
- Level: standard | publication
- Language of the reports: English (the only language of v1.0.0)
- Analysis ID (optional, the hub assigns `<SOURCE>-<YYYYMMDD>-<short name>`):

## Data
- Source and dataset:
- URL or reference:
- Extract date:
- Legal status: published aggregated statistics | open survey microdata
- Licence (for example CC0, CC BY-NC-SA 4.0), and whether it allows redistribution:
- Files:
- Source profile: existing (name) | new source
- Codes for masked or not reported cells, and their meaning if known:
- Known breaks in reporting (changes of record system, reporting areas, definitions):

## Outcomes
One line per outcome. Outcomes are analysed apart and never pooled.

| Alias (2–3 letters) | Label | Case (numerator) | Denominator | Direction in words | Is a higher share worse? (must be yes) | Benchmark: value, source, and the direction it was stated for (optional) | Filter | Case in words (singular, plural) |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

## Contexts and strata
- Area: variable, label (region, country, municipality) and plural, categories to keep:
- Sociodemographic dimensions, in order, each with its categories in order (label in tables, words in running text):
- Unit of the counts in words (singular, plural; default individual, individuals):
- Colour group of areas in the figures (optional):
- Example areas for Figure 2 and Table 3, three, from low to high (optional):
- Order of the categories in the figures (optional):
- Dimension of the pair of the most evident modification components (optional; default the first dimension with two categories):

## Period
- Periods to include:
- The period in words (singular, plural; for example month, months):
- Pooled into one period: yes (the only option of v1.0.0; an analysis per period is a spec per period)

## Questions of the scope of v1.0.0
The analysis chat asks these before it drafts or locks a specification, and records each answer in the analysis log. Each comes with what v1.0.0 can do.

1. **Language of the reports.** v1.0.0 writes the full report and the report sheet in English (`report_language: en`). Swedish is refused, and is a request for a later version.
2. **Direction and benchmark.** Is a low or a high share desirable? v1.0.0 classifies high-risk strata and words its reports (Question 6, the high-risk and low-risk strata, false negatives and positives, the red of the heatmaps) for a share where a higher share is worse, and needs `higher_is_worse: true` for every outcome.
   - If a higher published share is better, which unfavourable case is analysed instead (as the waiting-time study counts waits over 90 days instead of the published share within 90 days)? Anything else is refused.
   - An outcome whose direction is not a judgement (as the choice of a private general practitioner in the S-MAIHDA preprint) is worded in v1.0.0 as a share where a higher share is worse. The analysis chat tells the user so and records it in the analysis log. Neutral wording is a request for a later version.
   - Does a benchmark (target) value exist, and what is its source? v1.0.0 states it in the full report and compares it with the overall share (met or not, and by how many points), with the areas (by crude share and by EAR) and with the strata, and draws it as a line on page 1 of the report sheet (`outcomes[].benchmark`: a share from 0 to 100 and its source in words). It applies to the analysed case, where a higher share is worse, so it is met at or below it. A benchmark stated for the published direction (at least 80% completed within 90 days) is converted to the analysed case (at most 20% long waits), and the analysis log records both. A strategy of universal or targeted interventions worded from the benchmark is a request for a later version.
3. **Which area level?** S-MAIHDA needs areas: a region, a municipality, a care unit or another organisational unit, at least two. A design without a geographic or organisational context, such as strata only, is outside v1.0.0 and is refused.
4. **Many areas, strata or outcomes?** The layout of the report sheet, Figure S2 and the heatmaps is tested for 3 to 25 areas, 2 to 12 strata and 1 to 2 outcomes. Beyond that, how should the sheet and the figures present them? v1.0.0 can render all of them (every number checked, but the sheet may run beyond two pages and Figure S2 is crowded), the strata can be reduced by merging categories, or a group of areas can be analysed in a spec of its own. Other presentations (the highest and lowest only, the larger areas, one sheet per group within one analysis) are requests for a later version. The choice is recorded in the analysis log; the run writes a warning there.
5. **Does the source publish its margins?** With masked cells, v1.0.0 needs the published area totals, national totals and one-way margins, to check the stratum table and to run the masking handlings H2 to H6; without them the build stops. A table of strata only, with no masked cell, is read with the profile `stratum_table`, which builds the margins from the strata.
6. **Strata with fewer than 10 individuals (`settings.minn`)?** v1.0.0 handles them by the rule of the engine. A stratum below minn is left out of the measures that give every stratum the same weight: the size-standardised VPC\*, the coAUC\*, the coAUC\*EAR, the EAR of the areas, and the size-standardised decomposition with its shares CCI, G and CMI. It keeps its own share with its (wide) Wilson interval and its place in every measure that counts individuals (the crude shares, the crude VPC, the coAUC, the classification of Question 6), in the tables and in the figures. The full report states how many strata this concerns. minn is 10 by default, the method's minimum for the equal-weight measures. Keep the default? It can be lowered: minn = 1 puts every stratum in every measure, at the cost of binomial noise. Merging categories is another option. An area in which no stratum reaches minn, or a sociodemographic stratum that reaches it in no area, has no EAR or no shared component, and the build stops with this question.
7. **Pool the periods?** v1.0.0 pools the periods of a spec into one analysis (`period.pooled: true`). An analysis per period is a spec per period; several unpooled periods in one spec are refused.
8. **Primary handling of masked cells.** v1.0.0 uses complete case as the primary handling and H2 to H6 as sensitivity analyses; another primary handling is refused.
9. **Shares near 100%?** v1.0.0 treats the floor of the scale (an expected share below 0%) in its readings, not a ceiling (an expected share above 100%). If some strata have shares near 100%, the analysis runs, and the analyst notes say that the ceiling is not treated.
10. **Strata with fewer than 30 individuals (`settings.small_stratum`)?** v1.0.0 keeps such a stratum in every measure, unless it is also below minn (question 6). It does not draw a stratum below small_stratum in Figure 3a or in the strip plots of the report sheet, and leaves it out of the range of stratum shares in the text and of the most evident modification components of Question 2. The full report states how many strata this concerns. small_stratum is 30 by default, an ESS convention for what is drawn. Keep the default? It can be lowered, so that more small strata are drawn with their wide intervals.

## Settings (change only what differs from the defaults)
- Minimum stratum size for the equal-weight measures (`minn`, default 10; question 6):
- Smallest stratum drawn in Figure 3a and on the report sheet (`small_stratum`, default 30; question 10):
- Bootstrap (B, seed):
- Classification threshold:
- Weights (microdata only):
- Masked cells, primary handling: complete case (default)
- Sensitivity analyses: masking handlings H2 to H6 when masked cells exist (default) | other, stated as a change of numerator and denominator:
- Design constants the text may write without a key (for example a statutory limit):

## Words of the reports (optional)
- Title:
- Definition of a case, one sentence:
- Note on the unit and the source:

## Further questions
Questions beyond the six of the ESS preprint that the full report should answer, each with the measure that answers it (a new release of the toolkit if the measure is not in it):

## What the hub should know about the source
Definitions, exclusions, answers from the publisher, documents to read:
