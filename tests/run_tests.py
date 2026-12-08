"""
Runs the tests of smaihda-hub and writes TEST_REPORT.md (build prompt, step 3). Called by tests/run_tests.sh.

Groups: fast (on every pull request and push to main in GitHub Actions) and golden (on every tag); "all" runs both. Each
test is a program of tests/ run as a subprocess; exit status 0 is a pass, 77 a skip with its reason, anything else a
failure. The report names the commit it was produced from and whether the working tree was clean, the environment, one
row per test with what it checks and its summary line, every failing line, the planted errors by kind, the skipped tests
with their reasons, and what is not tested. It states no result of an analysis: the golden tests compare the hub with
reference files and report counts and agreement.

Run: python tests/run_tests.py [fast|golden|all] [--no-stress] [--out <work folder>] [--report <path>]
     The golden ESS tests read the ESS stratum table from SMAIHDA_ESS_TABLE; without it they are skipped.
     --no-stress (v1.4.0, E5 of the review of v1.3.0): the stress test is not run here, and the report says that it runs
     in the golden job of GitHub Actions. A local run of a build may use it only when the diff from the release in force
     touches neither the report sheet, the figures nor the tables (docs/maintenance/build_prompt.md). Without the flag,
     every test runs.
"""
import argparse
import datetime
import os
import re
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PY = sys.executable

# id, group, program and arguments ({out} = the test's own work folder, {ref} = the folder of golden/vt/test_results),
# what it checks
TESTS = [
    ("unit/test_keys", "fast", ["tests/unit/test_keys.py"],
     "The key system of hub/keys.py: keys and their formats, arrays, spec keys, the keys file. v1.5.0 (D3): planted keys of Questions 2 and 4 and of the level held at one value in designs areas and strata, refused by hub/build_results.py and hub/check_report.py, with clean controls in two_level and the keys of the groups. The keys of a table read from a PDF are refused in two_level and pass in areas and strata (the review of STOP B, N1)."),
    ("unit/test_spec", "fast", ["tests/unit/test_spec.py"],
     "The specification of hub/spec.py on the golden VT spec: its defaults, the pairing of twin_dimension, the masking "
     "handlings, sensitivity_extra and weights, and the lock (a change after locking is caught), each refusal with its "
     "word. Run by the runner from v1.4.0 (it was not before). v1.4.0: the mode, the rules of the request and the rules "
     "applied (J5, V24), with a clean control and eight planted refusals; after the review of STOP B, the plurals (V23): "
     "county, counties, child, children, census, censuses and no period word as clean controls, and a missing plural of "
     "the unit, the area, the period and a case, countys, censuss and a digit in the unit refused with their question; "
     "a number word in the unit refused at locking (C1), with the golden spec as the clean control."),
    ("unit/test_scope", "fast", ["tests/unit/test_scope.py"],
     "The scope of the hub: a spec with a report sheet in another language than English or Swedish, with an outcome where "
     "a higher share is not worse, with fewer than two areas, with unpooled periods, another primary masking handling or "
     "another threshold of the classification is refused with a message that names the question for the user and no "
     "version of the hub, with a planted error; areas, strata or outcomes beyond the tested ranges give a warning "
     "with its question; a benchmark is validated at locking (a valid one loads, with and without its statement for the "
     "published direction; a value outside 0 to 100, a missing source, an unknown field, an incomplete statement and a "
     "value not converted from the published direction are refused); v1.2.0: the declaration of units outside the "
     "stratum grid (outcomes[].outside_grid) loads with and without n and cases and is refused with an unknown field, an "
     "empty meaning, no source, n below 1 or more cases than n; v1.3.0: status, rerun_of, source.breaks and "
     "exclude_area_periods load when valid, and a break in a period outside the periods or in an unknown area, a "
     "left-out area-period with an unknown area or period or without its reason or source, another status and a rerun_of "
     "with an invalid SHA-256 are refused (V14 to V17); a number word in a text of the specification that a report "
     "quotes stops the locking with the path and the word, and the texts of the golden and synthetic specs pass (C1); a "
     "spec whose data file is missing loads for the check of a text only (D6). v1.5.0 (V25, V26): a spec of design areas and one of design strata load with their defaults; each field that does not apply in its design is refused with its question, one planted row each (among them twin_dimension and figures.category_order in design strata and a missing plural of the area in design areas, after the review of STOP B); a published table of a PDF loads in design areas and is refused with a SHA-256 that differs, none, a DOI that differs from its table profile, and as a table of areas in design strata. v1.6.0: a period with a space, a full stop or a slash refused at locking with its question, and 2011–2013 passing (V28); in a design with one grouping, a quoted text naming the level held at one value refused at locking with its question, table-driven, with the same texts in two_level and the four golden PDF specifications as clean controls, and a dataset title and a benchmark source that name the strata locking as citations and set aside by C32, while the same words outside the citation fail C32 (task item 1.2, D21). v1.6.0, package 4: a denominator_definition with a number word or a semicolon, and one that is not a text, refused (V29); the published table read with the approved table profile bmj_table2 by name, and a name not in profiles/tables/ and the PDF of the other article with that profile refused (4.4)."),
    ("unit/test_text_rules", "fast", ["tests/unit/test_text_rules.py"],
     "v1.6.0 (task item 1.2): each rule of hub/check_report.py that reads the text of a report against the locking of the specification. A table holds one row for each labelled rule of its docstring and each style rule of check() and check_sheet(): a rule applied at locking must refuse its probe both in a report and in a quoted text at locking (hub/spec.py text_problems()), and a rule not applied names why. A rule without a row, or a row without its rule, fails. Planted: text_style() without the semicolon, the terms of one grouping removed from the locking, and a rule added to the docstring without a row."),
    ("unit/test_docs", "fast", ["tests/unit/test_docs.py"],
     "The documents against the code (from v1.0.1): the defaults table of docs/how_the_hub_works.md equals hub/spec.py "
     "(DEFAULT_SETTINGS, DEFAULT_MASKING, the defaults of the words, the required fields), the records (TEST_REPORT.md, "
     "docs/build_log.md, docs/releases/) stay outside MANIFEST.sha256 and the other documents inside it, and every path "
     "named in the current documents exists, with no project document but claude/HUB_changelog.md and "
     "claude/HUB_registry.md; v1.1.0: the top level of the repository holds only the hub, the Swedish glossary of "
     "docs/reporting_rules.md equals hub/sv.py, and the documents of item 3 name no version of the hub; v1.4.0: every "
     "pointer to a section of the analysis guide names its number and its title and they agree (F4), and CITATION.cff, "
     ".zenodo.json and the README name the same authors (J3), and the golden job of GitHub Actions runs the stress test "
     "(E5), each section of the request that the defaults table names holds or describes the field (J4), and CLAUDE.md "
     "and docs/claude/project_instructions.md share their section Rules in every chat word for word, within the 16,000 "
     "characters of the project instructions of Claude Code (J1); after the review of STOP B, step 3 of the README names "
     "both modes and the review of the package, and the template of the release checklist pastes the project "
     "instructions at the tag; v1.5.0: the records of the stops stay outside the manifest, the sections of the request "
     "named in the documents exist and the one of the mode holds it (g), the diagram and its links (i.1), the table of "
     "mistakes (i.2), the glossary (i.4), a chat reads its prompt itself with pasting as the fallback, the stops committed "
     "on the branch and the version line of each prompt (j), the checks for a plan at STOP A (k), and the check of the "
     "tested commit in the release checklist (f); each with planted errors and a clean control. Round 2 of the review of STOP B of v1.5.0 (R1): the rule that a tested commit made again leaves out the checklist and the report of STOP B of the earlier round, in the release checklist, in the build prompt and the review prompt with their version lines, and in the table of mistakes, each removed (planted) and found. v1.6.0, package 4: the help of the fields of a published PDF names what the request needs (4.2), the four fields of Appendix B that apply only in design two_level say so (4.7), and templates/se_regions.yaml holds the 21 regions with unique codes and letters equal to the golden BMC Table 5 and BMJ Table 2 specifications (4.5), each with planted errors; the defaults table has the row of outcomes[].denominator_definition, no default."),
    ("unit/test_workflows", "fast", ["tests/unit/test_workflows.py"],
     "The workflows of GitHub Actions (v1.4.0, E7): release_assets.yml is started only by a published release, uses "
     "actions/checkout alone, pinned to the full SHA of v7.0.1 without kept credentials, has contents: write at the top "
     "only and never pushes, tags, calls the API or changes a release; every other workflow reads only. Its two steps, "
     "run with bash and a stand-in for gh: notes stored with CRLF pass and the three files are attached, attached files "
     "are compared and never replaced, and differing notes, a differing attached file and a missing notes file stop it. "
     "No workflow pipes output into a reader that stops early, such as grep -q (review of STOP B, item 9). Planted: a "
     "push trigger, a checkout pinned to @v4, a second action, a git push, permissions of the job, contents: write in "
     "tests.yml, the line of the first STOP B that piped gh into grep -qxF, | head -1 in tests.yml, and that line run "
     "with a stand-in for gh that writes one name at a time, which reproduces the race."),
    ("unit/test_review_tools", "fast", ["tests/unit/test_review_tools.py"],
     "The tools of a review (v1.3.0): hub/compare_results.py finds equal two locked results files that differ only in the "
     "times of creation and locking, and reports one scalar changed, a key removed, an array changed and another field of "
     "meta changed, with exit status 1; hub/measure_sheet.py gives 0 text blocks beyond their column on a clean page and "
     "finds a cell wider than its column; setup.sh --check installs nothing, writes environment_versions.txt and exits 0 "
     "with everything present, and exits 1 naming R with Rscript left off PATH. v1.6.0 (4.6, D13): hub/review_bundle.py "
     "gathers the golden BMJ Table 2 case with stage 1, a request, a decisions file and a locked run, with a manifest "
     "that verifies and a specification that loads in the bundle; a file changed after it was gathered, a missing "
     "decisions file and a missing PDF are each found, and the command line ends with STOP and exit 1."),
    ("unit/test_release", "fast", ["tests/unit/test_release.py"],
     "The check of the tested commit, python -m hub.manifest --tested <SHA> (v1.5.0, item f), on a git repository built "
     "by the test: the checklist of an earlier version in the tree and the CHANGELOG.md entry dated with the committer "
     "date in the commit's own time zone pass (clean controls); the checklist of its own version in the tree, an entry "
     "dated one day before the commit, a CHANGELOG.md without the heading of the version and a SHA that names no commit "
     "are each found (planted). R1 of round 2 of the review of STOP B of v1.5.0: the report of STOP B of its own version in the tree is found (planted), and that of an earlier version passes (clean control)."),
    ("request/test_request", "fast", ["tests/request/test_request.py", "--out", "{out}"],
     "The request template in Word (v1.4.0, J4, rebuilt at STOP W from Johan's form): the committed "
     "templates/request_template.docx holds the content controls and paragraphs of a fresh generation from "
     "templates/request_fields.yaml, every tag of the source once (the key of each text field, <field>=<value> of each "
     "check box), and two generations give the same bytes; the blank form is read with its defaults, with an error for "
     "each required field and group; a filled example is parsed through the tags to the expected answers. Planted "
     "errors, each with the filled example as its clean control: a field missing, a control without its tag, an unknown "
     "tag, two boxes ticked in a group of one choice, no box ticked in a required group, Other: ticked without its text, "
     "a text without its box, no dimension, an empty required field, a date not YYYY-MM-DD, outcome 2 with One ticked "
     "and outcome 2 without its denominator each give an error that names the field; the command line ends them with "
     "STOP and exit 1. v1.6.0 (form version 4): every control is locked against deletion (planted, one without its lock); "
     "forms of version 4 and 3 parse with the same answers; a control deleted with its answer left in its cell gives the "
     "error that quotes that text; the row Denominator informs outcomes[].denominator_definition."),
    ("profiles/test_profiles", "fast", ["tests/profiles/test_profiles.py", "--out", "{out}"],
     "Source profiles (v1.1.0): every profile of profiles/ passes the schema of hub/profile.py; the long table of the "
     "second structure written as an Excel workbook and read with a profile file given by its path gives the same locked "
     "results as its CSV twin, every scalar but the name of the source file and every array; the lock and meta.profile "
     "hold the SHA-256 of the profile file, and the package holds the file; inspect reads the workbook. Planted errors, "
     "each with a clean control: a profile file changed after locking stops the run, and a profile file without codes, "
     "with a field outside the schema or with a delimiter for an Excel file is refused, naming the field."),
    ("sdb/test_sdb", "fast", ["tests/sdb/test_sdb.py", "--out", "{out}"],
     "Exports of Socialstyrelsen's statistical database (v1.2.0, items 1 to 4 and 6), synthetic, written by "
     "tests/synthetic/make_sdb.py: an annual export read with socialstyrelsen_sdb_year gives exactly the n and cases of "
     "every stratum, and K, N and cases, of its monthly twin (periods_reported, _masked and _unreported differ by "
     "construction), the index columns taken from the year row; generated margins in the wide reader and in long_csv, "
     "with a region-month not reported in every cell accepted and one partly not reported refused, against twins with "
     "totals; the stop B10 without a count of zero; inspect, stage1 and run end with STOP and exit 1, no traceback; units "
     "outside the stratum grid declared (outcomes[].outside_grid), monthly (four of six months) and annual (one period), "
     "run end to end with every check passed and stated in the data report, the analysis log, the full report, Table B, "
     "Figure 1 and both report sheets, with a clean control; run --decisions places the decisions in both analysis logs "
     "before the package and its manifest. Planted errors, each with a clean control: the footer line read as data, a row "
     "after the footer, a masked cell with margins.generate, units outside the grid not declared, declared beside a "
     "masked cell, a wrong declared total, a one-way margin below its strata, a declaration without n and cases at "
     "locking, a decisions file missing or empty. v1.3.0: socialstyrelsen_sdb reads three index columns counted from the "
     "year row, and index_columns: 4 planted in a profile of three is named by the stop of the measures; Table A holds the "
     "cases and the share of each area-period, equal to the stratum-period table of stage 1. v1.4.0: B3, B4, B6, R2, R3 "
     "and Q1 (sections 8 to 12 of the test); after the review of STOP B, totals built from the strata with one "
     "region-month and with a region left out as a whole run end to end, and the data report names the built total and "
     "one word for the region-periods; 'published region totals' planted and found by C27 with the area word, the "
     "sentence of the first STOP B on the left-out units planted and found by C27, and a second word for the "
     "region-periods planted and found; the rule "
     "on the share does not flag a swing common to every region and flags a jump of one region beside it. v1.6.0: an export with a title and a footer keeps both in the data report, each with one full stop, and dates the source 'extracted' (clean control)."),
    ("unit/test_complement", "fast", ["tests/unit/test_complement.py", "--out", "{out}"],
     "Decision D15 (v1.5.0): the analysed case formed as the denominator minus the published count (outcomes[].case_from: "
     "complement, hub/spec.py V27, hub/ingest.py complement()). Planted: a complement without a denominator, with the "
     "denominator as its case, an unknown case_from, a count not in source.measures, a favourable share without the "
     "complement (the message of V2), a count larger than its denominator. Clean controls: the synthetic long table with "
     "masked cells read with the complement equals it with the unfavourable count published (stratum table, margins, "
     "pattern, masked units, reconciliation, H2 to H6); microdata with the complement equal the unfavourable value named; "
     "the BMJ tables as no use of statins and the BMC tables as published, through the build; with the pinned engine on "
     "BMJ Table 2 the VPC, VPC*, coAUC and coAUC* and their bootstrap intervals equal for the share and its complement, "
     "the flagged groups not. v1.6.0: with case_from complement the column of the published count in the data report is headed 'Complement of the published count', with the heading of v1.5.0 planted and found."),
    ("unit/test_figures", "fast", ["tests/unit/test_figures.py", "--out", "{out}"],
     "v1.6.0 (task items 3.1 to 3.4; D7, D8): the toy example of S8 File and the synthetic designs areas and strata run end to end with every check passed; the record of the figures holds the rows of the geometric check of Figures 1 and 3a (hub/figures/common.py Layout), each 'ok' (C37), and check 7 of each sheet finds no two labels that overlap (C38); the rows of the panel of the sheet are those of Figure 3a, top down, the lowest share at the top, in each design. Planted: Figure 1 with one outcome as v1.5.0 drew it (an arrowhead in the air), a long line in the box Excluded, the label of the overall share of Figure 3a crossed by its line, a failed row read by check_figures(), the panel with the pitch of v1.5.0, the Swedish band labels on one line on a narrow scale, and the order of Figure 3a of v1.5.0 in design areas."),
    ("golden/pdf/test_extract", "fast", ["tests/golden/pdf/test_extract.py", "--out", "{out}"],
     "The route from a table of a published PDF (v1.5.0, task items d and e), hub/pdf_table.py on the two articles of "
     "tests/golden/pdf/input/ (CC BY 4.0): BMJ Open 2023 Tables 2 and 3 and BMC Health Serv Res 2025 Tables 5 and 6 "
     "give 21, 24, 21 and 36 rows, every share reproduces its printed percentage, the rows sum to the printed total "
     "(BMC from Table 4 and its heading), the strata form the full grids of 2 x 2 x 3 x 2 and 2 x 3 x 3 x 2, the "
     "characters U+2003 and BEL are replaced and recorded, the CSV does not depend on the spacing of the text layer, "
     "and read again it gives the same bytes (clean controls). Planted: a changed digit, a missing row, a row from the "
     "wrong table (two), a decimal comma, a separator of thousands below its digits and none above, a stratum twice and "
     "one missing, a CSV changed after the extraction, a changed PDF, an unknown field of the table profile. v1.6.0: a share at a tie passes by either rounding and the data report marks it; the four golden tables give the CSV bytes of v1.5.0; their data reports write no 'Title: .' or 'Footer: .', the size of the smallest group with the word of the unit, and the source 'downloaded', with 'n =' in that row planted and found. Package 4 (4.4): the four table profiles are approved profiles of profiles/tables/, read by name with the SHA-256 of their PDF; a name reads the approved profile and never a file beside the specification; a name not there, the PDF of the other article and an approved profile without pdf_sha256 each stop."),
    ("golden/malmo/test_malmo", "fast", ["tests/golden/malmo/test_malmo.py"],
     "The Malmö stratum table of the S-MAIHDA preprint (S5 File): the R engine reproduces the output published as "
     "S6 Text, text_numbers_decomposition.py (S6 File) confirms the numbers of the text from the hub's derived "
     "quantities, and the hub runs end to end with every check passed, the report sheet rendered as PDF with every label "
     "inside its column and the page. With its single period, no generated text names the combination of the area and the "
     "period or the anomaly rule, with the sentence of v1.0.0 planted on the report sheet as an error and found (v1.0.1)."),
    ("synthetic/test_synthetic", "fast", ["tests/synthetic/test_synthetic.py", "--out", "{out}"],
     "Known structure, with tolerances set before the run: equal shares give coAUC* and coAUC within 1.5 points of "
     "50 and a corrected VPC* within 0.1 points of 0; additive shares give a CMI of at most 1.0%; modification placed "
     "in two named strata gives them the largest |modification component|, with their signs. Second structure: a long "
     "table with 7 areas, 3 dimensions, 4 quarters, masked cells and an area-quarter not reported (level publication), "
     "and respondent records with a survey weight that aggregate to a known stratum table; both run end to end with "
     "every check of the full report and the report sheet passed. The long table without its published margins stops "
     "with the question of the margins (hub/build_strata.py B10). Benchmark: the long table carries one stated for the "
     "analysed case, the microdata one stated for the published direction and converted; the locked keys equal the spec "
     "and the comparisons recomputed from the arrays, the full report, the report sheet (one line, the legend, Question 1) "
     "and the analysis log state it, and the labels of both report sheets, rendered as PDF, lie inside their column and "
     "the page. v1.5.0: the known structure of equal shares in design areas and in design strata, with the same tolerances for the groups."),
    ("minn/test_minn", "fast", ["tests/minn/test_minn.py", "--out", "{out}"],
     "Strata below settings.minn, hand-computed with exact fractions (3 areas by 3 strata, one stratum of 5 individuals "
     "below minn = 10, one of 10 below small_stratum = 15, level publication): every scalar and array value of the "
     "locked results equals the hand computation within 1e-9 (the strata of n >= minn in p*, the EARs, the decomposition, "
     "the uncorrected partition, the standardised Tjur reading, coAUC*, coAUC*EAR; every stratum in the crude shares, the "
     "crude partition and Tjur reading, the coAUC and the classification; a null decomposition and its own share and "
     "Wilson interval for the stratum below minn); the identities of the derived quantities with the engine; the figures "
     "and the full report by the rule; minn = 1 puts every stratum in every measure; example areas below minn stop the "
     "run (R14); a stratum that reaches minn in no area stops the build (B11). v1.5.0: a group below minn in design areas and in design strata leaves the coAUC* (hand-computed) and enters the coAUC, with no stop."),
    ("golden/s8/test_toy", "fast", ["tests/golden/s8/test_toy.py", "--out", "{out}"],
     "The toy example of S8 File (3 areas by 2 strata): the hub, run end to end, gives every measure, variance and "
     "cell value that the spreadsheet computes by formula, within 1e-9, and the check cells of the spreadsheet are 0."),
    ("wording/test_wording", "fast", ["tests/wording/test_wording.py", "--out", "{out}"],
     "No article, verb or construction of the generated texts depends on what a word of the spec names: five runs that "
     "reach every branch of the wording (second structure long table and microdata, golden Malmö, the hand-computed "
     "case of minn, and the long table with a single quarter and masked cells) render the full report, the report sheet and the data report with the words of every spec of the "
     "tests and of two more sets (case and dimension words beginning with a vowel, case words naming a person, "
     "irregular plurals, a label with a capital), and hub/check_report.check_wording() finds no article before a word "
     "of the spec, none of the four patterns of the review (the risk of a, in a <dimension> pattern, without a, arose), "
     "no preposition or verb before the words of a stratum, no plural formed with an s, no lower-cased label and no "
     "hyphen that joins a word of more than one word (with a planted error and a clean control); every rendered report "
     "sheet passes the check of the layout, every label and every word of its text inside its column and the page. "
     "v1.0.1: with a single period no text names the combination of the area or a stratum with the period or the "
     "anomaly rule; every base rendered with every count set to 1 (full report with its tables and captions, report "
     "sheet, data report, Figure 1) holds no count of one before a plural, with a planted error and a clean control. "
     "v1.1.0: the section Checks counts the periods of the analysis and names those of the source where they differ, "
     "with the sentence of v1.0.1 planted as an error and found. v1.2.0: two more bases, synthetic exports of the "
     "statistical database with units outside the stratum grid (four of six months, and one year), and their words as an "
     "eleventh set; on every base the report sheet, the full report with its captions and Figure 1 name the periods of "
     "the analysis, with the range and the count of the source planted on the sheet and found. v1.4.0 (F2): an eighth "
     "base, the monthly export with the status preliminary, rerun_of, two known breaks and a left-out region-month; "
     "(J5) in mode exceptions with both rules of the request applied, minn 1 and the units outside the grid declared. v1.5.0: two more bases, design areas and design strata over four quarters with masked cells, with every word set and every count 1. v1.6.0: no two full stops side by side in the text of any full report or sheet (C35); the clauses of the benchmark met by the groups with counts 0, 1 and 2 in each clause and design, the three clauses of two_level in all their combinations ('none' and 1 with 'its', 2 with 'their'), with '1 met it by their share' and '0 met it by their share' planted and found (C36)."),
    ("swedish/test_swedish", "fast", ["tests/swedish/test_swedish.py", "--out", "{out}"],
     "The report sheet in Swedish (v1.1.0): the golden VT and Malmö cases and the long table of the second structure, "
     "with their Swedish words, run end to end with every check passed, the Swedish sheet among them (every number in its "
     "Swedish form against the locked file, the words of the strata, the bands and the areas, no decimal point, a closed "
     "vocabulary) and the layout of both sheets; the package holds the Swedish sheet and the English one beside it; both "
     "carry the same numbers, and the English sheet is that of the spec without its Swedish words. The grammar of the "
     "Swedish sheet (no gendered determiner, definite ending or gendered adjective on a word of the spec, no preposition "
     "before the words of a stratum, no count of one before a plural) with four Swedish word sets (en and ett nouns, "
     "words of more than one word, a person and an event) and every count 1, with every label and line inside its "
     "column. Planted errors, each with a clean control: an English word left, a decimal point, a word that assumes the "
     "gender of the area and a definite ending on it. v1.2.0: two more runs, synthetic exports of the statistical "
     "database with units outside the stratum grid (four of six months, and one year), whose Swedish sentence on them "
     "passes the grammar and the vocabulary; every Swedish sheet names the periods of the analysis, with the range and "
     "the count of the source planted and found. v1.4.0 (F2): a sixth run, the monthly export with the status "
     "preliminary, rerun_of, two known breaks and a left-out region-month, with their Swedish words, through the grammar "
     "with every word set and every count 1, and the vocabulary. v1.5.0: two more runs, design areas and design strata with their Swedish words, through the vocabulary, the grammar with every word set and every count 1, and the layout. v1.6.0: the benchmark met by no group reads 'uppnåddes totalt men inte i någon av' and 'uppnåddes inte totalt och inte i någon av', in two_level and design areas (D5); the data line reads 'uttag den', and 'hämtad den' with source.pdf_table set, inside the closed vocabulary (D6)."),
    ("matrix/test_matrix", "fast", ["tests/matrix/test_matrix.py", "--out", "{out}"],
     "The configurations of a specification in a pairwise design (v1.3.0, T1 and T2): eight runs cover every pair of "
     "values of level, example areas, masked cells (none, masked, masked with no handling), units outside the stratum "
     "grid, one or several periods, status, known breaks and left-out area-periods, on synthetic exports of the "
     "statistical database with three index columns read by socialstyrelsen_sdb and an outcome label with a digit and no "
     "design constant, four of them with a Swedish sheet; each runs end to end with every check passed, among them the "
     "references to tables and figures and the sentences on the sensitivity analyses of the full report, and passes "
     "check_wording(), check_wording_sv() and the statements of its configuration (status, breaks, left-out area-periods, "
     "the panel of shares of Table A, the rebuild do-file at level publication). v1.4.0 (B4): masked cells x units "
     "outside the grid is in two runs, whose data reports list the region-months with masked cells and every one-way "
     "margin; a masked cell in a region-month with units outside the grid stops with its message (planted). One period x "
     "left-out area-periods is refused at validation. Planted errors, each with its run as the clean control: the sentences of D1 of v1.2.0, the references "
     "of D2 and A1, the sentence of A2, a number moved after a long URL (D3), and a stray 90 outside the label on an "
     "English and a Swedish sheet (D4). v1.4.0 (J5): three runs in mode exceptions, one with the rule outside_grid "
     "applied and one with the rule no_stratum_reaches_minn (minn 1), and the others in mode steps; each run gives the "
     "mode in the analysis log, each rule applied in Data and strata and the log, and the registry row in thirteen "
     "columns with its mode and the review Pending; planted: the sentence or the log row of a rule removed, a sentence "
     "written where none applies (C29), and a specification in mode exceptions without the status or units.person, "
     "refused before it is locked. Each data report lists the words of the reports, with a Swedish column for a Swedish "
     "sheet (B27). After the review of STOP B: the rules of the request in mode steps (run 8) are logged as not applied. v1.5.0: design areas and design strata with four quarters at level publication (Tables SI-5 and S1, Figure S9 and the Stata kit written) and with one at level standard, every check passed, Questions 2 and 4 not applicable, H6 or H5 run or recorded as not run with its reason; and their sheets with two and three outcomes, measured by hub/measure_sheet.py. Each of these runs passes check_wording(), with the caption of Figure S9 of a8b3da5 planted, and the swatch of the share in the legend of the sheet has the colour of the panel, with the grey swatch planted (the review of STOP B of v1.5.0, F1 and F3). v1.6.0: every run dates its source 'extracted' (the English sheet 'extract of', the Swedish 'uttag'), never 'downloaded' (D6)."),
    ("planted_errors/test_planted_errors", "fast", ["tests/planted_errors/test_planted_errors.py", "--out", "{out}"],
     "Errors planted in a correct full report, keys file, report sheet, figures keys and toolkit, in the benchmark "
     "of a small case (typed in the text, a line that differs from the spec, a missing line), the four sentences of "
     "the review of the wording planted in the golden VT reports, and a stratum that cannot wrap, longer than its "
     "column, planted in the golden VT sheet, must be caught; the counts by kind are given below. v1.5.0 (D5): the sentences of Questions 2 and 4 with one grouping, a value in their place, a sentence about the decomposition and one about the level held at one value, and in design areas a row of Table S1 that names the strata, each found, with both designs as clean controls."),
    ("golden/pdf/test_auc", "golden", ["tests/golden/pdf/test_auc.py", "--out", "{out}"],
     "The designs with one grouping on tables of published articles (v1.5.0, task item e; D10): the four analyses of "
     "tests/golden/pdf/specs/ (BMJ Open 2023 Tables 2 and 3 as no use of statins, the complement of D15, and BMC Health Serv "
     "Res 2025 Tables 5 and 6 as published) run in full at level standard with every check passed; the coAUC of each "
     "grouping, rounded to three decimals, equals the AUC printed on the table's own line for the model with that grouping "
     "alone, read from the text layer; the reference of the full model (BMJ) is refused (planted); Questions 2 and 4 read "
     "the sentence of D5 and no keys file holds a key of them or of the level held at one value; the sheets with 21, 24 "
     "and 36 groups measured by hub/measure_sheet.py. v1.6.0: the full report, the sheet and the data report of each run date the source 'downloaded', never 'extracted' (D6)."),
    ("golden/vt/test_build", "golden", ["tests/golden/vt/test_build.py", "--out", "{out}"],
     "From the raw extract of 17 September 2026: the stratum tables, margins, masking and data report of the VT "
     "package v1.9.1, with the confirmed record-system changes flagged (Södermanland September 2025 in both phases, "
     "Blekinge treatment February and March 2026)."),
    ("golden/vt/test_engine", "golden", ["tests/golden/vt/test_engine.py", "--out", "{out}"],
     "The pinned engine, the R twin and the derived quantities reproduce the VT package v1.9.1 exactly (point "
     "estimates and interval limits as floating-point numbers, printed lines); Python and R agree to 8 decimals on "
     "every point estimate."),
    ("golden/vt/test_sensitivity", "golden", ["tests/golden/vt/test_sensitivity.py", "--out", "{out}"],
     "The masking handlings H2 to H6 reproduce those of the VT package v1.9.1."),
    ("golden/vt/test_results", "golden", ["tests/golden/vt/test_results.py", "--out", "{ref}"],
     "The locked results reproduce every kept scalar of VT_results_locked.json (v1.9.1), value and interval limits, "
     "and its arrays, with ==; the values of the glmer fits of the random-effects comparison, fixed by pattern, pass "
     "when they are identical at the precision at which the reports print them and within a relative difference of "
     "1e-5 (floor 1e-12), since the optimiser stops at a convergence tolerance; every key is in the catalogue; KEYS.md is generated from the code; the Stata kit's expected "
     "values equal those of the VT do-file (the kit is not run in Stata)."),
    ("readme_run/test_readme", "golden", ["tests/readme_run/test_readme.py", "--reference", "{ref}", "--out", "{out}"],
     "Without Claude: the command of docs/how_the_hub_works.md (section Running an analysis) on the golden VT spec "
     "ends with every check passed, its package holds the full report, the report sheet, the keys, the log and the "
     "manifest, its locked results equal those of golden/vt/test_results with ==, and the precision at which its reports "
     "print the glmer values is the one that golden/vt/test_results applies. v1.3.0: the check command of HANDOFF.md runs "
     "in the unpacked package; the second structure, its profile file in a subfolder, run again from its package with the "
     "data placed as HANDOFF.md says, gives locked results equal to the package's (hub.compare_results); a rerun is named "
     "<ID>_r2_package.zip with <ID>_r2_registry_row.md. v1.4.0: the column Source of the registry row begins with the "
     "publisher (F3)."),
    ("stress/test_stress", "golden", ["tests/stress/test_stress.py", "--out", "{out}"],
     "Stress case beyond the tested ranges (60 areas, 24 strata, 3 outcomes, level publication, generated by the test): "
     "the run passes the three checks of the reports, the layout of the report sheet included (every label and every "
     "word of its text inside its column and the page), and writes "
     "the three scope warnings with their questions into the analysis log; the same table with strata from 8 individuals "
     "(below settings.minn) runs to the end with every check passed, its derived quantities apply the minn rule of the "
     "engine, its figures record each stratum below minn by the rule and its full report states them. The layout of "
     "the figures at this size beyond their labels is judged by eye, not by the test."),
    ("engine_version/diff_results", "golden", ["tests/engine_version/diff_results.py", "--out", "{out}"],
     "The golden VT and Malmö cases under smaihda v1.9.0 (6daa022) and v1.10.0 (1ec2dc4), in Python and R: every "
     "estimate compared with a tolerance of 1e-9 (a larger difference counts as a change) and every printed line word "
     "by word; a change at the printed precision would stop the "
     "release."),
    ("golden/ess/test_programs", "golden", ["tests/golden/ess/test_programs.py"],
     "The programs of the ESS supplement (SI-2, SI-4, SI-4b, SI-5), run with the pinned engine on the ESS stratum "
     "table, reproduce the published outputs line by line (the line naming the R and lme4 versions of SI-4b aside)."),
    ("golden/ess/test_derived", "golden", ["tests/golden/ess/test_derived.py"],
     "hub/derived.py reproduces the numbers of the text of the ESS preprint (version 2), starting from the 78 of "
     "SI-2c's validation against v1.23; the numbers that differ between v1.23 and the preprint are listed with "
     "their reasons."),
    ("golden/ess/test_weighted", "golden", ["tests/golden/ess/test_weighted.py"],
     "The weighting path of v1.10.0: the hub's weighted versions reproduce the published ESS SI-3 output (three "
     "outcomes, unweighted and two weights, point estimates and interval limits)."),
]
ONE_OFF = [
    "hub Table 1 against `tables/Table1.md` of the VT package v1.9.1: 396 values of 44 rows, exact equality (the VT "
    "column of patient-chosen waiting left out)",
    "hub Table 3b (treatment) against `tables/Table3_tr.md`: exact equality of every value",
    "hub Tables A1 and A2 against `tables/TableA_fv.md` and `tables/TableA_tr.md`: 308 cells each, exact equality "
    "with the masked counts",
    "hub Table 6 against `tables/Table6.md`: every value of VT present; the hub adds K to the row of Question 2",
    "hub Figure 3b of treatment against `SI-6_Figures/fig3b_deviations_heatmap_treatment.png`: visual comparison "
    "(values, bold cells, dotted outlines, empty cells)",
]
UNTESTED = [
    "The Stata validation kit (hub/stata_kit.py) is generated and its expected values are checked against the VT "
    "do-file, but it is not run in Stata before the release (Johan, 2026-11-20). The VT results it would check are "
    "identical to those validated in Stata on 2026-10-20.",
    "The weighting path of engine v1.10.0 is tested only where the ESS stratum table is supplied "
    "(golden/ess/test_weighted), never in GitHub Actions; the synthetic microdata test runs a weighted version end to "
    "end without a published reference.",
    "SI-3b of the ESS supplement (bootstrap of the individual records) needs the ESS records and is not part of v1.0.0.",
    "The patient-chosen sensitivity analysis of VT is out of scope (withdrawn in VT, rerun pending).",
    "The wording test (wording/test_wording) checks the text of the full report, the report sheet and the data report "
    "with the words of every spec of the tests; the words inside the figure images (axis labels, legends, the boxes of "
    "Figure 1) are not read by a test, nor is their fit in the boxes of Figure 1 where an area or period label has more "
    "than one word (\"combinations of European country and census reported\"; no spec of the tests has one), and the "
    "words of a stratum are those of the spec's category texts, whose default, where a category has no text, is its "
    "label in lower case.",
]


STRESS = "stress/test_stress"


def stress_line(a):
    """v1.4.0, E5: where the stress test ran."""
    if a.group == "fast":
        return "Stress test: not part of the fast group; it runs in the golden job of GitHub Actions."
    if a.no_stress:
        return ("Stress test: not run here (`--no-stress`, E5 of the review of v1.3.0); it runs in the golden job of "
                "GitHub Actions on the same commit.")
    return "Stress test: run here."


def git(*a):
    try:
        return subprocess.check_output(["git", "-C", ROOT, *a], text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:                                                # noqa: BLE001
        return ""


def environment():
    p = os.path.join(ROOT, "environment_versions.txt")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return [l.strip() for l in f if l.strip() and not l.startswith("date:")]
    return [f"python: {sys.version.split()[0]}"]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("group", nargs="?", default="all", choices=["fast", "golden", "all"])
    ap.add_argument("--out", default=None)
    ap.add_argument("--report", default=os.path.join(ROOT, "TEST_REPORT.md"))
    ap.add_argument("--no-stress", action="store_true",
                    help="do not run stress/test_stress here; it runs in the golden job (E5)")
    a = ap.parse_args(argv)
    work = a.out or tempfile.mkdtemp(prefix="smaihda_tests_")
    ref = os.path.join(work, "golden_vt_results")
    commit, dirty = git("rev-parse", "HEAD"), git("status", "--porcelain", "--untracked-files=no")
    rows, details, t0 = [], {}, time.time()
    for tid, group, prog, what in TESTS:
        if a.group != "all" and group != a.group:
            continue
        if a.no_stress and tid == STRESS:                                                     # v1.4.0, E5
            print(f"NOT RUN {tid}: --no-stress; it runs in the golden job of GitHub Actions (E5)", flush=True)
            continue
        out = os.path.join(work, tid.replace("/", "_"))
        cmd = [PY] + [x.replace("{out}", out).replace("{ref}", ref) for x in prog]
        t = time.time()
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        txt = (p.stdout + "\n" + p.stderr).strip()
        lines = [l for l in p.stdout.splitlines() if l.strip()]
        summary = lines[-1] if lines else (p.stderr.strip().splitlines() or ["no output"])[-1]
        status = "PASS" if p.returncode == 0 else "SKIP" if p.returncode == 77 else "FAIL"
        rows.append((tid, group, what, status, summary.strip(), time.time() - t))
        details[tid] = txt
        notes = [l[5:].strip() for l in p.stdout.splitlines() if l.startswith("NOTE ")]
        rows[-1] = rows[-1] + (notes,)
        print(f"{status} {tid} ({time.time() - t:.0f} s): {summary.strip()[:300]}", flush=True)
        for nl in notes:
            print(f"    NOTE {nl[:600]}", flush=True)
        if status == "FAIL":                       # the failing lines in the log too, not only in the report artifact
            bad = [l for l in txt.splitlines() if l.startswith("FAIL") or "Error" in l][:40] or txt.splitlines()[-25:]
            print("\n".join("    " + l[:400] for l in bad), flush=True)
    n = {s: sum(r[3] == s for r in rows) for s in ("PASS", "FAIL", "SKIP")}
    L = ["# TEST_REPORT", "",
         f"Produced by `tests/run_tests.sh {a.group}{' --no-stress' if a.no_stress else ''}` on {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M} UTC "
         f"from commit `{commit or 'unknown'}` of smaihda-hub"
         + (", working tree clean." if not dirty else ", with uncommitted changes to tracked files:"), ""]
    if dirty:
        L += ["```", dirty, "```", ""]
    engine = subprocess.run(["git", "-C", os.path.join(ROOT, "engine"), "rev-parse", "HEAD"], capture_output=True,
                            text=True).stdout.strip()
    L += [f"Engine: the submodule `engine/` at `{engine}`.", "",
          "Environment: " + "; ".join(environment()) + ".", "",
          f"Result: {n['PASS']} passed, {n['FAIL']} failed, {n['SKIP']} skipped, of {len(rows)} tests "
          f"({(time.time() - t0) / 60:.0f} minutes).", "",
          stress_line(a), "",
          "| Test | Group | What it checks | Status | Summary line |", "|---|---|---|---|---|"]
    for tid, group, what, status, summary, _, _ in rows:
        L.append(f"| `{tid}` | {group} | {what} | {status} | {summary.replace('|', '/')} |")
    if any(r[6] for r in rows):
        L += ["", "## Notes of the tests", ""] + [f"- `{r[0]}`: {nl}" for r in rows for nl in r[6]]
    if "planted_errors/test_planted_errors" in details:
        kinds = {"error": [], "warning": [], "control": []}
        for m in re.finditer(r"^(PASS|FAIL) \[(error|warning|control)\] (\w+)", details["planted_errors/test_planted_errors"], re.M):
            kinds[m.group(2)].append(f"`{m.group(3)}`" + ("" if m.group(1) == "PASS" else " (FAILED)"))
        L += ["", "## Planted errors", "",
              f"The suite holds {sum(map(len, kinds.values()))} checks: {len(kinds['error'])} planted errors that must "
              f"fail, {len(kinds['warning'])} pair of swapped numbers that must give the CONTEXT warning, and "
              f"{len(kinds['control'])} clean controls that must pass.", "",
              "- Planted errors: " + ", ".join(kinds["error"]) + ".",
              "- Warning: " + ", ".join(kinds["warning"]) + ".",
              "- Clean controls: " + ", ".join(kinds["control"]) + "."]
    failing = [r for r in rows if r[3] == "FAIL"]
    if failing:
        L += ["", "## Failing lines", ""]
        for tid, *_ in failing:
            bad = [l for l in details[tid].splitlines() if l.startswith("FAIL") or "Error" in l][:30]
            L += [f"`{tid}`:", "```", *(bad or details[tid].splitlines()[-15:]), "```", ""]
    skipped = [r for r in rows if r[3] == "SKIP"]
    if skipped:
        L += ["", "## Skipped", ""] + [f"- `{r[0]}`: {r[4]}" for r in skipped]
    L += ["", "## One-off comparisons of build chat 5 (not repeated by these tests)", "",
          "Made in the build work area with the VT package v1.9.1, which the repository does not hold; no fixture was "
          "added, so they cannot be repeated from the repository:", ""] + [f"- {x}" for x in ONE_OFF]
    L += ["", "## Not tested", ""] + [f"- {x}" for x in UNTESTED]
    with open(a.report, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"run_tests: {n['PASS']} passed, {n['FAIL']} failed, {n['SKIP']} skipped; report {a.report}")
    return 1 if n["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
