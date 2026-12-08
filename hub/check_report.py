"""
hub/check_report.py: the check of a text against the locked results and its keys file. The full report, the analyst
notes and any text written in a writing project from the package must pass it. Exit code 1 on any failure.

A text is written with every number as {key|spec} and rendered with hub/write_with_keys.py (or by the report
programs), which records one row per number in the keys file: key, spec, written, section, context.

Starts from check_manuscript_doc_VT.py of the VT tools (carried over through a chat, a source for generalisation).

Hard checks
1. Keys. Every row of the keys file is rendered again from the locked file and must give the text in "written". A key
   written from another version of the results, or a key that is not in the locked file, fails.
2. Numbers, both ways. After removing citations, references to tables, figures and the like, links, DOIs and the
   allow-list, the number tokens of the text must equal the numbers of the keys file as a multiset. A number in the
   text without a key row fails (typed by hand or copied). A key row whose number is no longer in the text fails.
3. Number words: one to ninety-nine, half, quarter, twice, fold (and -fold), also inside hyphenated words.
4. Style and terms: no semicolon outside citations, no em dash, no en dash except between digits, no exclamation mark.
   AUC only as coAUC, coAUC* or coAUC*EAR, never "contextual AUC". The superseded terms fail: "<area> ARD" without the
   asterisk, "common ARD", and "modification" other than in "modification component", "effect modification" or
   "contextual modification of inequalities" (CMI).
5. Citations, where a RIS file is given: every temporary citation {Author, Year} must match a record of it.
The figures (--figures): every value drawn and every number printed, as recorded by hub/figures, must equal the
locked file (check_figures()). The report sheet (--sheet): check_sheet(), below.
Not checked: a working appendix or the references, from the heading to the end of the text.
Formulas: a formula or a constant of the method (the band limits of Table 5) is written <span class="formula">...</span>.
Its text must be one that the toolkit generates for the spec (hub/tables.py, hub/report_full.py); it is then set aside
from the number check. Any other formula span fails.
Warnings (listed, not failures): the value words and signal phrases of the akademisk-ton skill, open flags in square
brackets, and key rows whose value no longer follows the words recorded in their context.

Adaptations (each change from the VT program):
  C1. The locked file, the spec and the text are given (--results, --spec, --text), in place of the package root; the
      check is also a function, check(), which returns the number of failures and the printed lines.
  C2. The allow-list is that of the build prompt (95, 1.96, 50, 100) plus the design constants of the spec, in place
      of 90 and the VT phrases; the fixed phrases are "to 8 decimals", "5% of the strata" and "fewer than / at least
      <small_stratum> individuals" with the setting of the spec.
  C3. The superseded terms name the area label of the spec ("region ARD" for VT, "country ARD" for ESS).
  C4. The citation check runs only where a RIS file is given (the reports of the hub cite in plain text); without it
      the check says so and does not fail.
  C5. The VT-only warnings ("individual", the unit being the care contact; "size weighted"; "excess") are removed.
  C6. In the cleaning of the text, bold marks (**) are removed and a single asterisk is kept, since the Markdown of the
      hub writes coAUC* and ARD* unescaped (VT: every unescaped asterisk removed, from a Claude Docs export).
  C7. The phrase "fewer than / at least <small_stratum> <unit>" takes the unit of the spec, and "version <n>" of a cited
      document is set aside.
  C8. The text after a heading "References" is not checked, as a working appendix.
  C9. Formula spans (see above), checked against the formulas of the toolkit. Spec keys ({spec.<path>|t}) are rendered
      from the spec. Text written through keys (names, labels, periods) is set aside as whole words only, so that a
      one-letter area code does not cut a word or a reference such as SI-5.
  C10. The context warning cleans the recorded context and the written text as it cleans the text (bold marks, tags,
      links), so that a row written after a bold label or a link is not reported as moved.
  C11. AUC only as coAUC, coAUC* or coAUC*EAR, and "contextual AUC" refused, in every text as on the report sheet
      (Johan, 2026-11-21, decision c; VT: AUC only after "contextual"). The full term "contextual area under the ROC
      curve" passes.
  C13. A text written through a key that is itself a number (an area code such as 18) counts as a number of the
      keys file, not as text set aside: set aside, it would cut the same digits out of every number of the text.
  C14. The words of the spec for the period, the unit and the area are not number words (a period called "quarter").
      In the check of the report sheet, the text written through keys is set aside before the patterns, so that a
      period such as 2026-Q1 is not cut by the pattern of the questions (Q1 to Q6).
  C12. check_figures() checks the strata below settings.small_stratum: each recorded stratum is below it and is
      treated as the rule of hub/figures/common.py states, every such stratum of the outcome is recorded in each
      figure that draws the outcome, and, given the text of the full report, the text holds the sentence written
      from the rule for the figures produced (Johan's review of part 7c, item 1).
  C15. check_figures() checks the strata below settings.minn as C12 checks the small strata (P7, Johan, 2026-11-21):
      each recorded stratum is below minn and treated as MINN_RULE of hub/figures/common.py states (hatched in Figures
      3b and 3c, left out of Figure S2), every such stratum of the outcome is recorded in each of these figures, a
      stratum left out of Figure S2 is not expected among its small strata, and, given the text of the full report and
      a stratum below minn, the text holds the sentence written from the rule.
  C16. check_sheet() checks the benchmark of the spec (R15): for each outcome with a benchmark, each panel of page 1
      draws one benchmark line whose key is <o>.bm.value, and the stored value equals the spec; an outcome without a
      benchmark draws none. With the PDF tools (Playwright), check_sheet_layout() checks that every label of page 1
      lies inside its column and the page (P2).
  C17. The phrase "fewer than / at least <minn> <unit>" is set aside as the phrase of small_stratum is (C2, C7), since
      the sentence of the strata below minn is written from the rule of the figures (C15), as that of the small strata.
  C18. check_wording() (new; Johan's review of 65c3feb, 2026-11-22): the constructions on the words of the spec, an
      article before a word of the spec and the patterns of the review, for the generated texts of the tests
      (tests/wording/test_wording.py, tests/planted_errors). spec_words() takes the plural of the period word from the
      spec (period.plural, V7 of hub/spec.py). Johan's review of f447220 (2026-11-22): check_wording() also finds a
      hyphen that joins a word of the spec of more than one word (HYPHEN), and check_sheet_layout() measures every
      word of the text of the sheet against the content box of its column (P2, text), with required=False for a run
      without a PDF, where a missing browser is reported and not failed.
  C19. v1.0.1, requests 1 and 2 (Johan, STOP A of 2026-11-23): check_wording() also finds, with one period, a word for
      the combination of the area or a stratum with the period and the anomaly rule (CROSS-SECTION: "0 area-tables were
      not reported", golden Malmö), and, in any spec, a count of one before a plural (COUNT ONE: "1 stratum-months in 1
      region-months, 1 individuals"). Both run in the tests only, as the rest of check_wording() does.
  C20. v1.1.0, item 4: check_period_count() finds a sentence of the section Checks that counts the periods of the
      source as those of the analysis ("(4 quarters)" for one analysed quarter of four, the known defect of v1.0.1). It
      runs in the tests only, as check_wording() does. v1.2.0, item 5: check_period_range() finds a report that names
      the periods of the source file where it describes the analysis: on the report sheet (English and Swedish), in the
      full report with the captions of its tables and in the lines of Figure 1, every range of periods ("X to Y", "X
      till Y") is the first and last period of the analysis, every count of pooled periods ("n months pooled", "n
      månader sammanslagna") is that of the analysis, no period of the source outside the analysis is named, and the
      keys periods.first and periods.last, which describe the source, are written in no report (periods.n only in the
      sentence of the section Checks, F15). Run by tests/wording/test_wording.py, with a planted error and a clean
      control.
  C21. v1.1.0, item 6: check_sheet(lang="sv") checks a Swedish report sheet: the numbers in their Swedish form (a decimal
      comma, a non-breaking space between the groups of thousands, 16,5 %) against the locked file, as the English sheet;
      the words of the strata, the bands and the names of the areas against the Swedish words of the spec and of the
      glossary (hub/sv.py); the Swedish number words; no decimal point in a number of the text; and a closed vocabulary,
      every word a word of the fixed phrases of hub/sv.py or of the Swedish words of the spec, so that an English word left
      on the sheet is found. check_wording_sv() checks the grammar rules of the Swedish sheet in the tests (C22).
  C23. v1.3.0, D3 (task of 2026-11-24): the context warning drops the first token of a recorded context where it holds a
      "/", since the window of 60 characters can begin inside a URL, a DOI or a path, which the cleaning removes from the
      text but cannot recognise in the cut context (a false warning in the Analysis summary, after the source URL).
  C24. v1.3.0, D2 and A1: check_references() finds a reference to a table or a figure that the full report does not hold:
      every "Table <n>", "Table <letter>", "Table SI-<n>", "Table S<n>", "Figure <n><letter>" and "Figure S<n>", with
      lists and ranges ("Tables 2 and 4", "Figures 3a to 3c"), and a bare "SI-<n>", must have its caption in the text
      ("Table 3" is held by "Table 3a", "Table A" by "Table A1"). A reference followed by "of the" names another document
      ("Table 1 of the S-MAIHDA preprint") and is set aside. Run on the full report by run_analysis.py and the tests;
      for another text with --references.
  C25. v1.3.0, D1 and A2: check_sensitivity_text() checks the sentences on masked cells and sensitivity analyses of the
      full report against the locked rows of the sensitivity analyses: "defines no sensitivity analysis" only where the
      specification defines none, "No cell was masked" in the Methods only where no outcome has a masked cell, the
      handlings "were not run" only where one was not run, the masked units "allocated or dropped in the sensitivity
      analyses" once for each outcome whose masked cells a handling treated, and every version named in the section
      "Sensitivity analyses" one that was run. Run on the full report by run_analysis.py and the tests.
  C26. v1.3.0, C1 and D4: text_style() applies the style checks of steps 3 and 4 to one text of the specification, so
      that hub/spec.py refuses at locking a text that the reports quote and this check would refuse after every estimate
      (the number word "one" in outcomes[].outside_grid.source). The texts of the specification that a report may
      write (hub/spec.py quoted_texts()) are set aside as whole spans before the numbers are counted, in check() and in
      both number checks of check_sheet(), so that their numbers are accepted inside them only (D4: "Wait over 90 days"
      as an outcome label without a design constant).
  C27. v1.4.0, the known defect B3 of v1.2.0 and v1.3.0 (with the area word of the specification after the review of
      STOP B): check_margin_words() refuses, where the hub built the totals
      (the key build.margins strata or records), a total, margin, n, cases, share or series called published, in the
      full report and in the data report. Run by run_analysis.py on both (stage1 on the data report).
  C28. v1.4.0, W2: check_person_sentence() requires the sentence that the counts are not of persons where
      units.person is false, and refuses it elsewhere, on the full report and on each report sheet. Run by
      run_analysis.py.
  C29. v1.4.0, J5: check_rules_applied() requires, for each rule of the request that the analysis chat applied
      (rules_applied), its sentence with its case in the full report and its row in the analysis log, and refuses a
      sentence of a rule that the specification does not record. Run by run_analysis.py.
  C30. v1.5.0 (task item c; D3 and D5 of the plan): design_failures() refuses, in the keys file of a text, of the report
      sheet and of the figures, a key or an array path that does not exist in the design of the specification (KEYS.md,
      column Designs): with one grouping a key of Questions 2 and 4 or of the level held at one value, the arrays of the
      most evident modifications and of the examples, and the fields of the decomposition in the arrays of the areas,
      the strata and the cells.
  C31. v1.5.0 (a defect of v1.1.0 to v1.4.0 that the golden PDF runs of this release meet): check_sheet() compares the
      numbers of a date written on the sheet with the stored date as numbers, so that the day 6 of "6 December 2026"
      matches the 06 of 2026-12-06; before, every extract date with a day from 1 to 9 failed the check of the sheet.
  C32. v1.5.0 (task item c; D5): check_one_grouping() requires, in a design with one grouping, the sentence "Not
      applicable: the source does not report the strata by area." (in Swedish "Ej tillämplig: källan redovisar inte strata
      uppdelade på områden.") for Questions 2 and 4 of the full report and of each report sheet, with no value in its
      place, and refuses a sentence about the level held at one value or about the decomposition (one_grouping_terms()).
      In design areas it also refuses the rows of Table S1 that name the strata (level publication). Run by
      run_analysis.py. v1.6.0 (task item 1.2; D21 of the plan): the rendered citations of the specification (hub/spec.py
      citation_spans(): the dataset and the sources of the benchmark, the breaks, the left-out area-periods and
      outside_grid) are set aside before the terms are sought, since a published title cannot be rewritten, and the
      locking applies the same terms to the other quoted texts (hub/spec.py text_problems()).
  C33. v1.5.0: check_references() sets aside the quoted texts of the specification (hub/spec.py quoted_spans()), so that a
      source named as a table of a published article is not read as a reference to a table of the report.
  C34. v1.6.0 (task item 1.1; R3 of the review of STOP A): every text in braces left after rendering fails, in the full
      report, the analyst notes and each report sheet, unless it is a temporary citation {Author, Year} (hub/keys.py
      CITATION); the checks set aside only that form. The detector is wider than KEY, since the defect it guards was a
      key that KEY did not match (a period written with an en dash): before, every text in braces was set aside as a
      citation, and such a key passed every check.
  C35. v1.6.0 (task item 1.3; #9 b and R12 of the review of STOP A): a doubled full stop ("indicator..", "et al..") fails
      as a style rule, an ellipsis aside: two full stops side by side after a word, a closing bracket or quote or a per
      cent sign, so that the status ".." of a cell that a source masks (a word of its own, after a space or a bar) and
      the space that the cleaning leaves of a removed tag ("sens.<version>.change") are not read as one. It reads the
      full report with its analyst notes (check(), step 4), each report sheet (check_sheet(), step 6) and the data
      report (doubled_stops(), run by run_analysis.py stage1 and run); text_style() refuses it in a quoted text at
      locking. A quoted text inside a sentence gets its full stop only where it lacks one (hub/spec.py full_stop()).
  C36. v1.6.0 (task item 2.1; #9 a, G1, G8, D5): check_wording() finds, in the clauses of the benchmark met by the groups,
      a count of zero written 0 and a possessive that does not follow the rule of the clause, "none" and 1 with "its", 2
      or more with "their" ("1 met it by their share", "0 met it by their share"). Run in the tests only, as the rest of
      check_wording().
  C37. v1.6.0 (task items 3.1 to 3.3; #9 c, d, f, G3, G4, G6; D8): check_figures() fails a row of the record of the
      figures with the spec "layout" that is not "ok": the geometric check of Figures 1 and 3a (hub/figures/common.py
      Layout, G7), a text outside its box, two boxes that overlap, an arrowhead that ends on no box or a box with other
      than one arrowhead, and a label crossed by its line without an opaque ground.
  C38. v1.6.0 (task item 3.4; comment 1 of #9, p, G9; R1): check_sheet_layout() (check 7) fails two labels of a panel of
      the report sheet whose boxes overlap, and two band labels of the band scale of page 1 that overlap, measured in
      Chromium as the rest of check 7.
Unchanged: the rest of the cleaning of the text, the token pattern, the multiset comparison, the number words, the style checks and the
context warning with --write-context.

Usage: python -m hub.check_report --results <ID>_results_locked.json --spec <spec.yaml> --text <text.md>
       --keys <keys.csv> [--ris <references.ris>] [--write-context <new keys file>] [--references | --full-report]
The specification is validated without its data files and without a profile file given by its path (v1.3.0, D6): the
check of a text reads no data, so it runs in an unpacked package as it stands.
"""
import argparse
import collections
import csv
import html
import json
import os
import re
import sys
import unicodedata

from hub import keys as K, spec as specmod

UNITS = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
TEENS = ["ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
TENS = ["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
WORDS = set(UNITS + TEENS + TENS + [f"{t}-{u}" for t in TENS for u in UNITS] +
            ["half", "halves", "quarter", "quarters", "twice", "fold", "double", "triple", "dozen"])
NUMWORD = re.compile(r"(?<![\w])(" + "|".join(sorted(map(re.escape, WORDS), key=len, reverse=True)) +
                     r")(?![\w])|\b\w+-fold\b", re.I)
TOKEN = re.compile(r"(?<![\w.])[−+\-]?\d[\d,]*(?:\.\d+)?(?![\w])")


def spec_words(spec):
    """The words of the spec for the period, the unit and the area, singular and plural (C14): a period word such as
    "quarter" is not a number word."""
    w = set()
    w |= set(specmod.period_words(spec))                                            # C18: the plural of the spec (V7, V23)
    for d in ((spec.get("units") or {}), ):
        w |= {str(x) for x in d.values()}
    w |= {spec["area"]["label"], spec["area"]["plural"]}
    return {x.lower() for x in w}
WARN = ["crucial", "critical", "robust", "novel", "powerful", "comprehensive", "groundbreaking", "notably",
        "importantly", "it should be emphasized", "it is worth noting", "highlights", "underscores", "shed light",
        "pave the way", "landscape", "delve", "not only", "rather than merely", "key "]
SUPERSEDED_OK = [r"\beffect modification\b", r"\bcontextual modification of (?:the )?inequalit"]


def allow(spec):
    a = {"95": "confidence level", "1.96": "critical value", "50": "lower end of the coAUC scale",
         "100": "upper end of the coAUC scale"}
    for dc in spec.get("design_constants") or []:
        a[str(dc["value"])] = dc["meaning"]
    return a


def unrendered(text):
    """C34 (v1.6.0): the texts in braces of a rendered text that are not a temporary citation {Author, Year} (hub/keys.py
    CITATION): a key left unrendered, whatever its path holds."""
    t = K.CITATION.sub(" ", text)
    return [m.group(0) for m in re.finditer(r"\{[^{}]*\}", t)]


def remove_patterns(spec):
    small = spec["settings"]["small_stratum"]
    unit = re.escape((spec.get("units") or {}).get("plural", "individuals"))
    minn = spec["settings"]["minn"]
    phrases = [r"\bto 8 decimals\b", r"\b5% of the strata\b",
               rf"\b(?:fewer than|at least) {small} (?:individuals|{unit})\b",
               rf"\b(?:fewer than|at least) {minn} (?:individuals|{unit})\b", r"\bversion \d+\b"]   # C17
    return phrases + [
        K.CITATION.pattern,                                                  # temporary citations (C34: only this form)
        r"ORCID:?\s*\d{4}-\d{4}-\d{4}-\d{3}[\dX]",
        r"\b(?:Tables?|Figures?|Additional files?|Sections?|Questions?)\s+\d+[a-z]?(?:\s*(?:,|and|to)\s*\d+[a-z]?)*",
        r"\bQ[1-6]\b", r"\b[A-Z]{1,3}-\d+[a-z]?\b", r"\bH[1-6]\b", r"\bB\.\d\b",
        r"\(20\d\d:\d+\)", r"\bv?\d+\.\d+\.\d+\b", r"\b[0-9a-f]{7,40}\b",
        r"\bChapter \d+\b", r"\bsections? \d+(?:\.\d+)*(?: and \d+(?:\.\d+)*)?\b", r"\bpoints? \d+(?: and \d+)?\b",
    ]


def superseded(spec):
    A = re.escape(spec["area"]["label"])
    return [(rf"\b{A} ARD(?!\*)", f"{spec['area']['label']} ARD without the asterisk (use {spec['area']['label']} ARD*)"),
            (r"\bcommon ARD\b", "common ARD (use shared stratum ARD component)"),
            (r"\bmodification(?!s? component)", "modification as a term of its own (use stratum ARD modification component)")]


def export_text(t):
    """A Markdown text as plain text, cut before a working appendix."""
    t = unicodedata.normalize("NFC", t)
    m = re.search(r"^#{1,6}\s*(?:\*\*)?\s*(?:Working appendix|References)\b", t, re.I | re.M)
    if m:
        t = t[:m.start()]
    t = html.unescape(t)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)
    t = re.sub(r"\[image:[^\]]*\]", " ", t)
    t = re.sub(r"<sup>.*?</sup>", " ", t, flags=re.S)
    t = re.sub(r"\^[^^\s]{1,12}\^", " ", t)
    t = re.sub(r"\[([^\]]*)\]\((?:https?://|mailto:)[^)]*\)", r"\1", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"https?://\S+", " ", t)
    t = re.sub(r"\b10\.\d{4,9}/\S+", " ", t)
    t = re.sub(r"(?<!\\)\*\*", "", t)                                 # bold marks; a single * stays (coAUC*, ARD*)
    t = re.sub(r"\\([\\`*_{}\[\]()#+\-.!|>~])", r"\1", t)
    t = re.sub(r"^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)*\|?\s*$", " ", t, flags=re.M)
    t = re.sub(r"(?m)^#{1,6}\s*", "", t)
    return t


def text_style(t, spec, lang="en"):
    """C26 (v1.3.0, C1): the style checks of steps 3 and 4 of check() (and of the Swedish sheet) on one text of the
    specification, before any estimate (hub/spec.py text_problems(), at locking): number words, semicolon, em dash, en
    dash outside a range of digits, exclamation mark, AUC other than coAUC, "contextual AUC", and the superseded terms;
    v1.6.0, a doubled full stop (C35). Returns [(what, word)]."""
    x = export_text(t)
    out = []
    if lang == "sv":
        out += [("a number word", m.group(0)) for m in NUMWORD_SV.finditer(x)]
    else:
        sw = spec_words(spec)
        out += [("a number word", m.group(0)) for m in NUMWORD.finditer(x) if m.group(0).lower() not in sw]
    out += [("a semicolon", ";") for _ in re.finditer(";", x)]
    out += [("an em dash", "—") for _ in re.finditer("—", x)]
    out += [("an exclamation mark", "!") for _ in re.finditer("!", x)]
    out += [("a doubled full stop", m.group(0)) for m in DOUBLE_STOP.finditer(x)]                        # C35 (v1.6.0)
    out += [("an en dash outside a range of digits", "–") for m in re.finditer("–", x)
            if not (x[m.start() - 1:m.start()].isdigit() and x[m.start() + 1:m.start() + 2].isdigit())]
    if lang != "sv":
        out += [("AUC other than coAUC, coAUC* or coAUC*EAR", "AUC") for m in re.finditer(r"AUC", x)
                if x[max(0, m.start() - 2):m.start()] != "co"]
        out += [("'contextual AUC'", m.group(0)) for m in re.finditer(r"contextual\s+AUC", x, re.I)]
        ok_spans = [m.span() for pt in SUPERSEDED_OK for m in re.finditer(pt, x, re.I)]
        for pat, what in superseded(spec):
            for m in re.finditer(pat, x, re.I):
                if not any(a <= m.start() < b for a, b in ok_spans):
                    out.append((f"a superseded term, {what}:", m.group(0)))
    return out


def context_head(c):
    """C23 (v1.3.0, D3): a recorded context without its first token where that token holds a "/": the window of 60
    characters may begin inside a URL, a DOI or a path, which export_text() removes from the text but cannot recognise
    once it is cut."""
    return re.sub(r"^\S*/\S*\s*", "", c)


def ris_records(path):
    recs, au, py, ti = set(), None, None, None
    for line in open(path, encoding="utf-8"):
        tag, _, val = line.partition("  - ")
        if tag in ("AU", "A1") and au is None:
            au = val.strip().split(",")[0]
        elif tag in ("PY", "Y1"):
            py = val.strip()[:4]
        elif tag == "TI":
            ti = val.strip()
        elif tag.startswith("ER"):
            recs.add((au if au else (ti or "").split(" (")[0], py))
            au = py = ti = None
    norm = lambda s: unicodedata.normalize("NFC", s).lower()
    return {(norm(a or ""), y) for a, y in recs}, norm


def ctx(s, i, j=None, before=50, after=25):
    j = i if j is None else j
    return s[max(0, i - before):j + after].replace("\n", " ")


FORMULA = re.compile(r'<span class="formula">(.*?)</span>', re.S)
DOUBLE_STOP = re.compile(r"(?<=[\w)\]\"'’%])\.\.(?!\.)")             # C35 (v1.6.0): an ellipsis (... or …) aside


def doubled_stops(text):
    """C35 (v1.6.0, task item 1.3): the doubled full stops of a Markdown text (the data report), each with its context.
    Returns (failures, lines)."""
    t = export_text(text)
    out = [f"   STYLE doubled full stop: ...{t[max(0, m.start() - 50):m.end() + 30]!r}" for m in DOUBLE_STOP.finditer(t)]
    out.append(f"doubled full stops: {len(out)} findings")
    return len(out) - 1, out


def whole(sp):
    return re.compile(r"(?<![\w])" + re.escape(sp) + r"(?![\w])")


def design_failures(rows, spec, p, field="key"):
    """C30 (v1.5.0, D3 and D5): the keys and array paths of a keys file that do not exist in the design of the spec, a key
    of Questions 2 and 4 or of the level held at one value in a design with one grouping. Returns the count, each
    written with p."""
    from hub import catalogue
    dz = specmod.design(spec)
    n = 0
    for r in rows:
        k = r[field]
        if k.startswith(("spec.", "layout.")):                                # layout.: C37, a check, not a key
            continue
        why = (catalogue.array_path_outside(k, dz) if k.startswith("arrays.") else
               None if catalogue.in_design(k, dz) else "a key that does not exist there (KEYS.md, column Designs)")
        if why:
            p(f"   KEY OUTSIDE THE DESIGN {k}: {why}, in design {dz}")
            n += 1
    return n


def check(R, spec, text_raw, rows, ris=None, write_context=None, formulas=None):
    """R: keys.Results of the locked file (with the spec); rows: the keys file; formulas: the formula texts that the
    toolkit generates for the spec (None: every formula span fails). Returns (failures, lines)."""
    out = []
    p = out.append
    fails = 0
    ALLOW = allow(spec)
    known = formulas or set()
    bad_f = [m.group(1) for m in FORMULA.finditer(text_raw) if m.group(1) not in known]
    for x in bad_f:
        p(f"   FORMULA not generated by the toolkit: {x[:80]!r}")
    n_f = len(FORMULA.findall(text_raw))
    text_raw = FORMULA.sub(" ", text_raw)
    text = export_text(text_raw)
    nocite = K.CITATION.sub(" ", text)                                                    # C34 (v1.6.0): citations only
    left = unrendered(nocite)                                                             # C34

    # 1. keys
    key_numbers, spans, k_fail = collections.Counter(), set(), 0
    for r in rows:
        try:
            written, nums = R.render(r["key"], r["spec"])
        except (KeyError, ValueError) as e:
            p(f"   KEY {r['key']}|{r['spec']}: {e}")
            k_fail += 1
            continue
        if written != r["written"]:
            p(f"   KEY {r['key']}|{r['spec']}: the keys file has {r['written']!r}, the locked file gives {written!r}")
            k_fail += 1
        if not nums and TOKEN.fullmatch(written.replace("−", "-")):                    # C13
            nums = [written]
        if nums:
            key_numbers.update(x.replace("−", "-") for x in nums if x.replace("−", "-").lstrip("+") not in ALLOW)
        else:
            spans.add(written)
    k_fail += design_failures(rows, spec, p)                                                     # C30
    for x in left:                                                                                # C34
        p(f"   UNRENDERED text in braces (C34): {x[:120]!r}")
    k_fail += len(left)
    fails += k_fail
    p(f"1. keys: {len(rows)} rows, {len(left)} texts in braces left after rendering, {k_fail} failures")
    fails += len(bad_f)
    p(f"   formulas: {n_f} formula spans, {len(bad_f)} not generated by the toolkit")

    # 2. numbers, both ways
    probe = text
    for sp in sorted(spans | set(specmod.quoted_spans(spec)), key=len, reverse=True):       # C26, D4
        probe = whole(sp).sub(" ", probe)
    for pat in remove_patterns(spec):
        probe = re.sub(pat, " ", probe)
    doc_numbers, where = collections.Counter(), collections.defaultdict(list)
    for m in TOKEN.finditer(probe):
        t = m.group(0).replace("−", "-").rstrip(",")
        if t in ALLOW or t.lstrip("+") in ALLOW:
            continue
        doc_numbers[t] += 1
        where[t].append(ctx(probe, m.start(), m.end()))
    extra = doc_numbers - key_numbers
    missing = key_numbers - doc_numbers
    for t, c in sorted(extra.items()):
        p(f"   NUMBER WITHOUT KEY {t!r} ({c} of {doc_numbers[t]} in the text): ... {where[t][-1]}")
    for t, c in sorted(missing.items()):
        rr = [r for r in rows if t in r["written"].replace("−", "-")]
        hint = f" (key {rr[0]['key']}|{rr[0]['spec']}, {rr[0]['section']}: ...{rr[0]['context'][-40:]})" if rr else ""
        p(f"   KEY NUMBER NOT IN THE TEXT {t!r} ({c} of {key_numbers[t]}){hint}")
    fails += sum(extra.values()) + sum(missing.values())
    p(f"2. numbers: {sum(doc_numbers.values())} in the text, {sum(key_numbers.values())} from keys, "
      f"{sum(extra.values())} without a key, {sum(missing.values())} keyed but not in the text")

    # 3. number words
    sw = spec_words(spec)
    nw = [(m.group(0), ctx(nocite, m.start(), m.end(), 40, 20)) for m in NUMWORD.finditer(nocite) if m.group(0).lower() not in sw]
    for w, cx in nw:
        p(f"   NUMBER WORD {w!r} ... {cx}")
    fails += len(nw)
    p(f"3. number words: {len(nw)}")

    # 4. style and terms
    st = []
    st += [("semicolon", m.start()) for m in re.finditer(";", nocite)]
    st += [("em dash", m.start()) for m in re.finditer("—", nocite)]
    st += [("exclamation mark", m.start()) for m in re.finditer("!", nocite)]
    st += [("en dash not in a range", m.start()) for m in re.finditer("–", nocite)
           if not (nocite[m.start() - 1:m.start()].isdigit() and nocite[m.start() + 1:m.start() + 2].isdigit())]
    st += [("AUC other than coAUC, coAUC* or coAUC*EAR", m.start()) for m in re.finditer(r"AUC", nocite)
           if nocite[max(0, m.start() - 2):m.start()] != "co"]                                        # C11
    st += [("'contextual AUC' (write coAUC or coAUC*)", m.start()) for m in re.finditer(r"contextual\s+AUC", nocite, re.I)]
    st += [("doubled full stop", m.start()) for m in DOUBLE_STOP.finditer(nocite)]                      # C35
    ok_spans = [m.span() for pt in SUPERSEDED_OK for m in re.finditer(pt, nocite, re.I)]
    for pat, what in superseded(spec):
        for m in re.finditer(pat, nocite, re.I):
            if not any(a <= m.start() < b for a, b in ok_spans):
                st.append((f"superseded term: {what}", m.start()))
    for what, i in st:
        p(f"   STYLE {what}: ...{ctx(nocite, i, None, 50, 30)}")
    fails += len(st)
    by = collections.Counter(w.split(":")[0] if w.startswith("superseded") else w for w, _ in st)
    p(f"4. style and terms: {len(st)}" + (f" ({', '.join(f'{k} {v}' for k, v in by.items())})" if st else ""))

    # 5. citations (C4)
    cites = [c for c in re.findall(r"\{([^{}]*)\}", text) if "|" not in c]
    if ris and os.path.exists(ris):
        recs, norm = ris_records(ris)
        miss = set()
        for c in cites:
            for one in c.split(";"):
                m = re.match(r"\s*([^,]+),\s*(\d{4}|submitted|in press)", one)
                if m and (norm(m.group(1).strip()), m.group(2)) not in recs:
                    miss.add(one.strip())
        for x in sorted(miss):
            p(f"   CITATION not in the RIS file: {{{x}}}")
        fails += len(miss)
        p(f"5. citations: {len(cites)} citations, {len(miss)} without a record")
    else:
        p(f"5. citations: no RIS file given, {len(cites)} temporary citations not checked")

    # warnings
    low = nocite.lower()
    warns = [(w, low.find(w)) for w in WARN if w in low]
    for w, i in warns:
        p(f"   WARN {w.strip()!r}: ...{ctx(nocite, i, None, 40, 40)}")
    flags = re.findall(r"\[[A-Z][A-Z0-9 ,:.'/()-]{3,}\]", text)
    flat = lambda s: re.sub(r"\s+", " ", s.replace("|", " ")).strip()
    ftext, moved = flat(text), []
    for r in rows:
        w, c = flat(export_text(r["written"])), flat(export_text(context_head(r["context"])))[-20:]   # C10, C23
        if not c or not w:
            continue
        hits = [m.start() for m in re.finditer(re.escape(w), ftext)]
        if not any(flat(ftext[max(0, h - 40):h]).endswith(c) for h in hits):
            moved.append(r)
    for r in moved:
        p(f"   CONTEXT {r['key']}|{r['spec']} {r['written']!r} no longer after '...{flat(r['context'])[-30:]}' ({r['section']})")
    p(f"   context: {len(moved)} of {len(rows)} key rows no longer after their recorded words")
    if write_context:
        ids, kept = {id(r) for r in moved}, []
        for r in rows:
            if id(r) not in ids:
                continue
            w = flat(r["written"])
            hits = [m.start() for m in re.finditer(re.escape(w), ftext)]
            if len(hits) == 1:
                r["context"] = ftext[max(0, hits[0] - 60):hits[0]].strip()
            else:
                kept.append(r)
        with open(write_context, "w", encoding="utf-8", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=["key", "spec", "written", "section", "context"])
            wr.writeheader()
            wr.writerows(rows)
        for r in kept:
            p(f"   CONTEXT KEPT {r['key']}|{r['spec']} {r['written']!r}: the value occurs more than once, edit by hand")
    p(f"   warnings: {len(warns)} words, {len(flags)} open flags" + (f": {', '.join(sorted(set(flags)))}" if flags else ""))
    p("RESULT: " + ("PASS" if fails == 0 else f"FAIL ({fails})"))
    return fails, out


# ---- references and sensitivity sentences of the full report (v1.3.0) -----------------------------------------------------
REF_ID = r"(?:SI-\d+|S\d+|[A-Z]\d?(?![a-z\-])|\d+[a-z]?)"
REF = re.compile(rf"\b(Tables?|Figures?)\s+({REF_ID}(?:\s*(?:,|and|to)\s*{REF_ID})*)")
CAP_TABLE = re.compile(rf"^\*\*Table ({REF_ID})[.( ]", re.M)
CAP_FIGURE = re.compile(rf"^Figure ({REF_ID})[.,( ]", re.M)
BARE_SI = re.compile(r"(?<!Table )(?<!Tables )\bSI-(\d+)(?![\w\-])")


def _expand(items):
    """The identifiers of a list or range of references: "3a to 3c" gives 3a, 3b, 3c and "2 to 6" gives 2 to 6."""
    toks = re.split(r"\s*(,|and|to)\s*", items.strip())
    ids, i = [toks[0]], 1
    while i < len(toks) - 1:
        sep, nxt = toks[i], toks[i + 1]
        if sep == "to":
            a, b = ids[-1], nxt
            ma, mb = re.fullmatch(r"(\D*)(\d+)([a-z]?)", a), re.fullmatch(r"(\D*)(\d+)([a-z]?)", b)
            if ma and mb and ma.group(1) == mb.group(1):
                if ma.group(2) == mb.group(2) and ma.group(3) and mb.group(3):
                    ids += [ma.group(1) + ma.group(2) + chr(c) for c in range(ord(ma.group(3)) + 1, ord(mb.group(3)) + 1)]
                elif not ma.group(3) and not mb.group(3):
                    ids += [ma.group(1) + str(n) for n in range(int(ma.group(2)) + 1, int(mb.group(2)) + 1)]
                else:
                    ids.append(b)
            else:
                ids.append(b)
        else:
            ids.append(nxt)
        i += 2
    return ids


def published_total(spec=None):
    """The pattern of C27: "published" before a total, margin, n, cases, share or series, alone or after "national",
    "area" or the area word of the specification in the singular or the plural ("published region totals"), and
    "Published total = "."""
    words = {"national", "area"}
    ar = (spec or {}).get("area") or {}
    words |= {str(w).strip().lower() for w in (ar.get("label"), ar.get("plural")) if w}
    alt = "|".join(re.escape(w) + " " for w in sorted(words, key=len, reverse=True))
    return re.compile(rf"\b[Pp]ublished (?:{alt}|)(?:totals?|margins?|n|cases|shares?|series)\b|\bPublished total = ",
                      re.IGNORECASE)


PUBLISHED_TOTAL = published_total()


def check_margin_words(margins, text, spec=None):
    """C27 (v1.4.0, B3): where the hub built the totals (margins, the value of the key build.margins, is "strata" or
    "records"), no total, margin, n, cases, share or series may be called published, also after the area word of the
    specification (spec, where given). Returns (failures, lines)."""
    out, bad = [], 0
    if margins in ("strata", "records"):
        for m in published_total(spec).finditer(text):
            ctx = re.sub(r"\s+", " ", text[max(0, m.start() - 40):m.end() + 40])
            out.append(f"   PUBLISHED '{m.group(0).strip()}' where the totals are built from the {margins}: ...{ctx}...")
            bad += 1
    out.append(f"totals called published where the hub built them: {bad} findings")
    return bad, out


def check_person_sentence(spec, text, lang="en"):
    """C28 (v1.4.0, W2): the sentence that the counts are of the unit and not of persons stands in a text (the full
    report, a report sheet) if and only if units.person is false. Returns (failures, lines)."""
    flat = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(text)))
    has = ("not of persons" if lang == "en" else "inte personer") in flat
    want = not specmod.unit_is_person(spec)
    out = [] if has == want else [f"   PERSON the sentence that the counts are not of persons is "
                                  f"{'missing' if want else 'written'}, and units.person is {not want}"]
    out.append(f"unit sentence: {len(out)} findings")
    return len(out) - 1, out


NOT_APPLICABLE = {"en": "Not applicable: the source does not report the strata by area.",              # D5 (USER)
                  "sv": "Ej tillämplig: källan redovisar inte strata uppdelade på områden."}


def one_grouping_terms(spec, lang="en"):
    """C32 (v1.5.0, D5): the words of a sentence about the level held at one value or about Questions 2 and 4, which no
    text of a design with one grouping may hold: the decomposition and the modification (CCI, G, CMI, EAR, ARD, the
    modification and the shared components, the A-SD strata), in design strata the area alone, and in design areas the
    strata within the areas."""
    terms = [r"\bCCI\b", r"\bCMI\b", r"\bEAR\b", r"\bARD\*?", r"\bcoAUC\*EAR\b", r"\bA-SD\b",
             r"modification component", r"shared stratum", r"additive shared gradient", r"\bγ"]
    if lang == "sv":
        terms += [r"modifieringskomponent", r"gemensamma skillnaden"]
    d = specmod.design(spec)
    if d == "strata":
        terms += [r"\barea alone\b", r"\bbetween (the )?areas\b", r"\bthe area level\b", r"\bcoAUC of the area\b",
                  r"\bendast områden\b", r"\bmed områden som enda kontext\b"]
    elif d == "areas":
        ar = spec.get("area") if isinstance(spec.get("area"), dict) else {}
        A, Ap = re.escape(str(ar.get("label") or "area")), re.escape(str(ar.get("plural") or "areas"))
        terms += [r"\bsociodemographic strata\b", r"\bstrata of\b", rf"\bstrata within (the |each )?({A}|{Ap})\b",
                  rf"\b{A} alone\b", r"\bstrata efter\b",
                  # the rows of Table S1 that name the strata (found in a run at level publication, v1.5.0)
                  r"\b[Ss]trata classified\b", r"\b[Vv]ariance between strata\b", r"\bsize of the stratum\b",
                  r"\b[Ss]tratum predictions\b", r"\bper stratum\b"]
    return terms


def check_one_grouping(spec, text, lang="en", kind="report"):
    """C32 (v1.5.0, task item c; D5 of the plan): in a design with one grouping, Questions 2 and 4 read the sentence of
    NOT_APPLICABLE, with no value in its place, and no sentence names the level held at one value. kind "report" reads the
    sections "Question 2" and "Question 4" of the full report, kind "sheet" the rows Q2 and Q4 of a report sheet. Returns
    (failures, lines); nothing is checked in two_level."""
    if not specmod.one_grouping(spec):
        return 0, []
    out = []
    flat = html.unescape(text)
    na = NOT_APPLICABLE[lang]
    if kind == "report":
        for q in ("Question 2", "Question 4"):
            m = re.search(rf"^#+ {q}\.[^\n]*\n(.*?)(?=^#+ |\Z)", flat, re.S | re.M)
            body = re.sub(r"\s+", " ", m.group(1)).strip() if m else None
            if body != na:
                out.append(f"   ONE GROUPING {q}: {body!r} in place of {na!r}")
    else:
        for q in ("Q2", "Q4"):
            m = re.search(rf"<span class='qn'>{q}</span>.*?</td>(.*?)<td class='mm'>", flat, re.S)
            cells = re.findall(r"<td>(.*?)</td>", m.group(1), re.S) if m else []
            bad = [c for c in cells if re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", c)).strip() != na]
            if not cells or bad:
                out.append(f"   ONE GROUPING {q}: {(bad or ['no row'])[0][:120]!r} in place of {na!r}")
    probe = re.sub(r"<[^>]+>", " ", flat)
    probe = probe.split("\n## References")[0].split("\n## Provenance")[0]
    probe = re.sub(r"\s+", " ", probe)
    for c in specmod.citation_spans(spec):            # v1.6.0 (task item 1.2; D21): a published title is set aside
        probe = probe.replace(c, " ")
    for t in one_grouping_terms(spec, lang):
        for m in re.finditer(t, probe):
            out.append(f"   ONE GROUPING a sentence about the level held at one value or Questions 2 and 4: ... "
                       f"{probe[max(0, m.start() - 50):m.end() + 30]!r}")
            break
    n = len(out)
    out.append(f"one grouping ({specmod.design(spec)}): {n} findings")
    return n, out


RULE_SENTENCE = "By a rule that the request chose before the data were seen"


def check_rules_applied(spec, text, log=None):
    """C29 (v1.4.0, J5): each rule of the request that the analysis chat applied (rules_applied) stands in the full
    report with its case, once, and in the analysis log (the rows of the log as (stage, step, decision, check)), and the
    full report writes no such sentence beyond them. Returns (failures, lines)."""
    flat = re.sub(r"\s+", " ", text)
    ra = [x for x in spec.get("rules_applied") or [] if isinstance(x, dict)]
    out = []
    if flat.count(RULE_SENTENCE) != len(ra):
        out.append(f"   RULE the full report writes {flat.count(RULE_SENTENCE)} sentence(s) of a rule of the request, and "
                   f"the specification records {len(ra)} (rules_applied)")
    for i, x in enumerate(ra):
        case = re.sub(r"\s+", " ", str(x.get("case") or "")).strip()
        if case and case not in flat:
            out.append(f"   RULE rules_applied[{i}] ({x.get('rule')}): its case is not in the full report")
        if log is not None and not any(r[1] == "Rule of the request applied" and str(x.get("rule")) in r[2]
                                       and case in re.sub(r"\s+", " ", r[2]) for r in log):
            out.append(f"   RULE rules_applied[{i}] ({x.get('rule')}): no row of the analysis log records it")
    out.append(f"rules of the request: {len(out)} findings")
    return len(out) - 1, out


def check_references(text_raw, spec=None):
    """C24 (v1.3.0, D2 and A1): every reference to a table or figure of the text names one whose caption the text holds.
    C33 (v1.5.0): with the spec, its quoted texts are set aside, since a source named as a table of an article ("Table 2
    of Merlo, Öberg et al.") is not a table of the report. Returns (failures, lines)."""
    tabs = set(CAP_TABLE.findall(text_raw))
    figs = set(CAP_FIGURE.findall(text_raw))
    text = export_text(text_raw)
    if spec is not None:
        text = re.sub(r"\s+", " ", text)
        for sp in specmod.quoted_spans(spec):
            text = text.replace(sp, " ")
    held = lambda x, have: x in have or any(h.startswith(x) and re.fullmatch(r"[a-z]|\d", h[len(x):]) for h in have)
    out, bad, n = [], 0, 0
    for m in REF.finditer(text):
        if re.match(r"\s*of the\b", text[m.end():]):
            continue                                                     # another document
        kind = "Table" if m.group(1).startswith("Table") else "Figure"
        for x in _expand(m.group(2)):
            n += 1
            if not held(x, tabs if kind == "Table" else figs):
                out.append(f"   REFERENCE {kind} {x} not in the report: ...{ctx(text, m.start(), m.end(), 50, 20)}")
                bad += 1
    for m in BARE_SI.finditer(text):
        if re.match(r"\s*of the\b", text[m.end():]):
            continue
        n += 1
        if not held("SI-" + m.group(1), tabs):
            out.append(f"   REFERENCE SI-{m.group(1)} not in the report: ...{ctx(text, m.start(), m.end(), 50, 20)}")
            bad += 1
    out.append(f"references: {n} references to {len(tabs)} tables and {len(figs)} figures of the report, {bad} not in it")
    return bad, out


def check_sensitivity_text(R, spec, text_raw):
    """C25 (v1.3.0, D1 and A2): the sentences on masked cells and sensitivity analyses against the locked rows of the
    sensitivity analyses. Returns (failures, lines)."""
    text = re.sub(r"\s+", " ", export_text(text_raw))
    rows = R.A.get("sensitivity") or []
    outs = spec["outcomes"]
    mt = list((spec.get("masking") or {}).get("sensitivity") or [])
    run = {o["alias"]: [r["tag"] for r in rows if r["outcome"] == o["alias"] and r["tag"] != "H1"] for o in outs}
    masked = {o["alias"]: (R.S.get(o["alias"] + ".build.masked_n") or {}).get("value", 0) > 0 for o in outs}
    defines = bool(mt or spec.get("sensitivity_extra") or spec.get("weights"))
    out, bad = [], 0

    def fail(what):
        nonlocal bad
        out.append(f"   SENSITIVITY {what}")
        bad += 1
    if "defines no sensitivity analysis" in text and defines:
        fail("the text says that the specification defines no sensitivity analysis; it defines "
             + ", ".join(mt + [x["tag"] for x in spec.get("sensitivity_extra") or []] + [w["prefix"] for w in spec.get("weights") or []]))
    if "No cell was masked, so the main analysis" in text and any(masked.values()):
        fail("the Methods say that no cell was masked; an outcome has masked cells")
    not_run = [o["alias"] for o in outs if any(t not in run[o["alias"]] for t in mt)]
    if ("were not run" in text) != bool(not_run and mt):
        fail("the text says that handlings of the masked cells were not run" if "were not run" in text else
             f"handlings of the masked cells were not run for {', '.join(not_run)}, and the text does not say so")
    treated = sum(1 for o in outs if masked[o["alias"]] and any(t in mt for t in run[o["alias"]]))
    said = len(re.findall(r"\(complete case\) and (?:allocated or dropped|allocated|dropped) in the sensitivity analyses", text))
    if said != treated:
        fail(f"{said} outcomes said to have their masked units allocated or dropped in the sensitivity analyses, "
             f"{treated} have a handling of masked cells run")
    m = re.search(r"(?m)^#{1,6}\s*Sensitivity analyses\s*$(.*?)(?=^#{1,6}\s)", text_raw + "\n# end", re.S)
    if m:
        ran = {t for v in run.values() for t in v} | {"H1"}
        for t in sorted(set(re.findall(r"\bH[1-9]\b", m.group(1)))):
            if t not in ran:
                fail(f"the section Sensitivity analyses names {t}, which was not run")
    out.append(f"sensitivity sentences: {bad} findings")
    return bad, out


# ---- the report sheet ----------------------------------------------------------------------------------------------------
# From manuscript/report_sheet/check_report_sheet.py (VT package v1.9.1). Adaptations: SC1. the locked file, the spec, the
# sheet and its keys file are given; SC2. the allow-list of the strict check is that of the build prompt plus the design
# constants and small_stratum of the spec (VT: 90, 1.96, 50, 100, 95, 30); SC3. text taken from the spec is recorded as
# spec.<path> and must equal the spec; stratum words (sd.words) must be words of the locked file; SC4. the package number
# check is hub/check_numbers.py; SC5. style check 6 accepts AUC only as coAUC, coAUC* or coAUC*EAR and refuses "contextual
# AUC" (VT: AUC only after "contextual"), since the sheet writes the terms of the full report (Johan, 2026-11-20).
# Unchanged: the checks 1 to 6 and their other rules.
ATTR = re.compile(r'([\w-]+)="([^"]*)"')
TABLE5_LIMITS = {50, 55, 61, 66, 72, 77, 100}


def _forms(x, lang="en"):
    out = {str(x)}
    try:
        f = float(x)
        for d in range(4):
            out.add(K.num(f, d, lang=lang))
        out.add(K.n0(f, lang))
    except (TypeError, ValueError):
        pass
    return out


NUMERIC_SV = re.compile(r"[−\-+]?\d{1,3}(?:\u00a0\d{3})*(?:,\d+)?")
TOKEN_SV = re.compile(r"(?<![\w.,\u00a0])[−+\-]?\d{1,3}(?:\u00a0\d{3})+(?:,\d+)?(?![\w])"
                      r"|(?<![\w.,\u00a0])[−+\-]?\d+(?:,\d+)?(?![\w])")
NUMWORD_SV = re.compile(r"(?<![\w])(?:två|tre|fyra|fem|sju|åtta|nio|tio|elva|tolv|tretton|fjorton|femton|sexton|sjutton|"
                        r"arton|nitton|tjugo|trettio|fyrtio|femtio|sextio|sjuttio|åttio|nittio|hälften|halva|dubbelt|"
                        r"fjärdedel(?:ar)?)(?![\w])", re.I)


def sv_canon(tok):
    """C21: a Swedish number as the English form without separators (2 665 119 as 2665119, 16,5 as 16.5)."""
    return tok.replace("\u00a0", "").replace(",", ".").replace("−", "-").rstrip(".")


def check_sheet(R, spec, html_paths, keys_path, lang="en"):
    """Checks 1 to 6 of the report sheet, and with lang sv the checks of the Swedish sheet (C21). Returns (failures,
    lines)."""
    from hub import check_numbers, sv as svmod
    out = []
    p = out.append
    fails = 0
    ALLOW = allow(spec)
    ALLOW[str(spec["settings"]["small_stratum"])] = "smallest stratum shown in the figure (rule of the ESS figure)"

    def stored(key):
        if key.startswith("spec."):
            v = spec
            for part in key[5:].split("."):
                v = v[int(part)] if isinstance(v, list) else v[part]
            return v
        return R.lookup(key)[0]
    NUMERIC = re.compile(r"[−\-]?[\d,]+(\.\d+)?") if lang == "en" else NUMERIC_SV
    digits = lambda x: re.findall(r"\d+", str(x))
    with open(keys_path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    labels, words = (R.labels, R.words) if lang == "en" else K.stratum_texts(spec, "sv")       # C21
    W = svmod.Words(spec) if lang == "sv" else None
    recorded, spans = set(), set()
    for r in rows:
        key, val = r["key"], stored(r["key"])
        for w in r["written_as"].split(" | "):
            if NUMERIC.fullmatch(w):
                ok = w in _forms(val, lang)
                recorded.add(w.replace("−", "-") if lang == "en" else sv_canon(w))
            elif key == "sd.labels":
                ok = w in labels.values(); spans.add(w)
            elif key == "sd.words":
                ok = w in words.values(); spans.add(w)
            elif key.startswith("spec."):
                ok = w == str(val); spans.add(w)
            elif lang == "sv" and re.search(r"\.band\.\w+$", key):                             # C21: the band in Swedish
                ok = w == svmod.BANDS.get(str(val)); spans.add(w)
            elif lang == "sv" and (key.endswith(".area_name") or key.endswith("_area")):          # C21: the area in Swedish
                ok = w == W.name(str(val)); spans.add(w)
            else:
                ok = w == str(val) or {int(x) for x in digits(w)} <= {int(x) for x in digits(val)}; spans.add(w)   # C31
            if not ok:
                p(f"KEY MISMATCH {key}: wrote {w!r}, stored {val!r}")
                fails += 1
    fails += design_failures(rows, spec, p)                                                      # C30
    p(f"1. keys: {len(rows)} keys, {sum(len(r['written_as'].split(' | ')) for r in rows)} strings, {fails} mismatches")

    def check_svgs(h):
        bad, n_marks, n_lab = 0, 0, 0
        for m in re.finditer(r"<svg\b([^>]*)>(.*?)</svg>", h, flags=re.S):
            a = dict(ATTR.findall(m.group(1)))
            if "data-d0" not in a:
                continue
            d0, d1, r0, r1 = (float(a[k]) for k in ("data-d0", "data-d1", "data-r0", "data-r1"))
            sc = lambda x: r0 + (x - d0) / (d1 - d0) * (r1 - r0)
            kind = "gauge" if 'class="gauge"' in m.group(1) else "fig"
            for el in re.finditer(r"<(circle|line)\b([^>]*)/>", m.group(2)):
                e = dict(ATTR.findall(el.group(2)))
                unit = float(e.get("data-u", "1"))
                pairs = []
                if "data-k" in e:
                    pos = e["cx"] if el.group(1) == "circle" else e["x1"]
                    if el.group(1) == "line" and e["x1"] != e["x2"]:
                        p(f"   MARK not vertical {e['data-k']}"); bad += 1
                    pairs.append((e["data-k"], e["data-v"], pos))
                if "data-k1" in e:
                    pairs += [(e["data-k1"], e["data-v1"], e["x1"]), (e["data-k2"], e["data-v2"], e["x2"])]
                for k, vtxt, pos in pairs:
                    n_marks += 1
                    val = stored(html.unescape(k))
                    if repr(val) != vtxt:
                        p(f"   MARK VALUE {k}: carries {vtxt}, stored {val!r}"); bad += 1
                    elif abs(sc(float(val) / unit) - float(pos)) > 0.002:
                        p(f"   MARK POSITION {k}: at {pos}, scale gives {sc(float(val) / unit):.3f}"); bad += 1
            for t in re.finditer(r'<text class="(tick|blim)" x="([\d.]+)"[^>]*>([^<]*)</text>', m.group(2)):
                n_lab += 1
                cls, x, lab = t.group(1), float(t.group(2)), t.group(3)
                val = int(lab)
                if cls == "tick":
                    ok = kind == "fig" and val % 10 == 0 and d0 <= val / 100 <= d1 + 1e-9 and abs(sc(val / 100) - x) < 0.002
                else:
                    ok = kind == "gauge" and val in TABLE5_LIMITS and abs(sc(val) - x) < 0.002
                if not ok:
                    p(f"   LABEL {cls} {lab!r} at {x} not valid"); bad += 1
        h = re.sub(r'<text class="(tick|blim)"[^>]*>[^<]*</text>', " ", h)
        return h, bad, n_marks, n_lab

    def check_benchmark(h):
        """C16: one benchmark line per panel of an outcome with a benchmark, whose stored value is that of the spec; none
        for an outcome without one."""
        bad, n = 0, 0
        for m in re.finditer(r'<svg\b([^>]*data-panel="([a-z]{2,3})"[^>]*)>(.*?)</svg>', h, flags=re.S):
            al = m.group(2)
            o = next((x for x in spec["outcomes"] if x["alias"] == al), None)
            lines = re.findall(r'data-k="' + re.escape(al) + r'\.bm\.value"', m.group(3))
            if o is None:
                continue
            if o.get("benchmark"):
                n += 1
                if len(lines) != 1:
                    p(f"   BENCHMARK {al}: {len(lines)} benchmark lines in the panel, 1 expected"); bad += 1
                key = f"{al}.bm.value"
                if key not in R.S or abs(R.S[key]["value"] - float(o["benchmark"]["value"])) > 1e-12:
                    p(f"   BENCHMARK {al}: the locked value {R.S.get(key, {}).get('value')!r} differs from the spec "
                      f"{o['benchmark']['value']!r}"); bad += 1
            elif lines:
                p(f"   BENCHMARK {al}: a benchmark line in the panel of an outcome without a benchmark"); bad += 1
        return bad, n

    ok_all, allow_all = check_numbers.acceptable(R.res, spec), check_numbers.allow_list(spec)
    for path in html_paths:
        name = os.path.basename(path)
        with open(path, encoding="utf-8") as f:
            h = f.read()
        bbad, nb = check_benchmark(h)
        h, bad, n_marks, n_lab = check_svgs(h)
        bad += bbad
        fails += bad
        p(f"2. plotted marks, {name}: {n_marks} values checked, {n_lab} axis labels and band limits checked, {nb} benchmark "
          f"lines checked against the spec, {bad} failures")
        h = re.sub(r"<style>.*?</style>", " ", h, flags=re.S)
        h = re.sub(r"<title>.*?</title>", " ", h, flags=re.S)
        ws = r"\s+" if lang == "en" else r"[^\S\u00a0]+"           # C21: the non-breaking space of a Swedish number stays
        if lang == "sv":
            h = re.sub(r"<sup>[a-h]</sup>", " ", h)                     # C21: the letters of the footnotes are not words
        t = re.sub(ws, " ", html.unescape(re.sub(r"<[^>]+>", " ", h)))
        probe = t
        quoted = specmod.quoted_spans(spec)                                                # C26, D4
        for sp in sorted(spans | set(quoted), key=len, reverse=True):                    # C14: the spans first
            probe = whole(sp).sub(" ", probe)
        probe = re.sub(r"\bQ[1-6]\b|\bTable \d+\b", " ", probe)
        badn = []
        TOK = TOKEN if lang == "en" else TOKEN_SV
        for m in TOK.finditer(probe):
            tok = m.group(0).replace("−", "-").rstrip(",") if lang == "en" else sv_canon(m.group(0))
            if tok in recorded or tok.lstrip("+") in recorded or tok in ALLOW:
                continue
            badn.append((tok, probe[max(0, m.start() - 40):m.end() + 15]))
        for tok, cx in badn:
            p(f"   NUMBER {tok!r} ... {cx}")
        fails += len(badn)
        p(f"3. strict number check, {name}: {len(TOK.findall(probe))} tokens, {len(badn)} unmatched")
        fails += check_numbers.check_text(t, ok_all, allow_all, f"4. number check (hub/check_numbers.py), {name}", p,
                                          lang=lang, spans=quoted)
        NW = NUMWORD if lang == "en" else NUMWORD_SV
        nw = [(m.group(0), t[max(0, m.start() - 30):m.end() + 20]) for m in NW.finditer(t)
              if m.group(0).lower() not in spec_words(spec)]
        for w, cx in nw:
            p(f"   NUMBER WORD {w!r} ... {cx}")
        fails += len(nw)
        p(f"5. number words, {name}: {len(nw)}")
        st = []
        st += [("semicolon", m.start()) for m in re.finditer(";", t)]
        st += [("em dash", m.start()) for m in re.finditer("—", t)]
        st += [("en dash not in a range", m.start()) for m in re.finditer("–", t)
               if not (m.start() > 0 and t[m.start() - 1].isdigit() and t[m.start() + 1:m.start() + 2].isdigit())]
        st += [("AUC other than coAUC, coAUC* or coAUC*EAR", m.start()) for m in re.finditer(r"AUC", t)
               if t[max(0, m.start() - 2):m.start()] != "co"]
        st += [("'contextual AUC' (write coAUC or coAUC*)", m.start()) for m in re.finditer(r"contextual\s+AUC", t, re.I)]
        st += [("doubled full stop", m.start()) for m in DOUBLE_STOP.finditer(t)]                     # C35
        for what, i in st:
            p(f"   STYLE {what}: ...{t[max(0, i - 40):i + 20]}")
        fails += len(st)
        p(f"6. style, {name}: {len(st)}")
        left = unrendered(t)                                                              # C34 (v1.6.0)
        for x in left:
            p(f"   UNRENDERED text in braces (C34): {x[:120]!r}")
        fails += len(left)
        p(f"7. texts in braces left after rendering, {name}: {len(left)}")
        if lang == "sv":                                                                  # C21
            fails += check_swedish_text(t, probe, spec, name, p)
    p("RESULT: " + ("PASS" if fails == 0 else f"FAIL ({fails})"))
    return fails, out


def check_swedish_text(t, probe, spec, name, p):
    """C21 (v1.1.0, item 6): the checks of a Swedish sheet. 8a. no decimal point in a number of the text (a Swedish number
    has a decimal comma; version numbers and ISO dates aside); 8b. every word of the text outside the texts written through
    keys is a word of the fixed phrases of hub/sv.py, of the glossary or of the Swedish words of the spec (a closed
    vocabulary), so that an English word left on the sheet is found. Returns the failures."""
    from hub import sv as svmod
    q = re.sub(r"\bv?\d+\.\d+\.\d+\b", " ", probe)                                 # version numbers (v1.10.0, 1.1.0)
    q = re.sub(r"\b20\d\d-\d\d(?:-\d\d)?\b", " ", q)                                  # ISO dates
    dp = [m for m in re.finditer(r"\d\.\d", q)]
    for m in dp:
        p(f"   DECIMAL POINT in Swedish text: ...{q[max(0, m.start() - 30):m.end() + 15]}")
    p(f"8a. decimal points in the Swedish text, {name}: {len(dp)}")
    voc = svmod.vocabulary(spec) | {"q1", "q2", "q3", "q4", "q5", "q6"}
    unknown = sorted({w for w in svmod.words_of_text(q) if w.lower() not in voc})
    for w in unknown[:20]:
        i = q.find(w)
        p(f"   WORD NOT IN THE SWEDISH VOCABULARY (an English word left?) {w!r}: ...{q[max(0, i - 30):i + 30]}")
    p(f"8b. closed vocabulary of the Swedish sheet, {name}: {len(unknown)} words outside it")
    return len(dp) + len(unknown)


LAYOUT_JS = """() => {
  const out = [];
  const tol = 0.75;                                   // px, about 0.2 mm
  document.querySelectorAll('.page').forEach((pg, pi) => {
    const P = pg.getBoundingClientRect();
    pg.querySelectorAll('svg').forEach(svg => {
      const r = svg.getBoundingClientRect();
      const col = svg.getAttribute('data-panel') || svg.getAttribute('class') || 'svg';
      svg.querySelectorAll('text').forEach(t => {
        const b = t.getBoundingClientRect();
        if (b.width === 0 && b.height === 0) return;
        const inCol = b.left >= r.left - tol && b.right <= r.right + tol && b.top >= r.top - tol && b.bottom <= r.bottom + tol;
        const inPage = b.left >= P.left - tol && b.right <= P.right + tol;
        out.push({page: pi + 1, col: col, text: t.textContent, ok: inCol && inPage,
                  over: [r.left - b.left, b.right - r.right, r.top - b.top, b.bottom - r.bottom].map(x => Math.round(x * 10) / 10)});
      });
      // C38 (v1.6.0): no two labels of a panel, and no two band labels of the band scale, overlap
      const panel = svg.hasAttribute('data-panel');
      const ts = Array.from(svg.querySelectorAll(panel ? 'text' : 'text.band')).map(t => [t, t.getBoundingClientRect()])
        .filter(([t, b]) => b.width > 0 && b.height > 0);
      for (let i = 0; i < ts.length; i++) {
        for (let j = i + 1; j < ts.length; j++) {
          const a = ts[i][1], c = ts[j][1];
          const w = Math.min(a.right, c.right) - Math.max(a.left, c.left), h = Math.min(a.bottom, c.bottom) - Math.max(a.top, c.top);
          if (w > tol && h > tol) out.push({page: pi + 1, col: col, text: ts[i][0].textContent + ' / ' + ts[j][0].textContent,
                                            ok: false, overlap: true, over: [Math.round(w * 10) / 10, Math.round(h * 10) / 10]});
        }
      }
    });
    pg.querySelectorAll('.ph-t, .ph-k, .li, h1, h2, .cap, .note, .sub').forEach(e => {
      const b = e.getBoundingClientRect();
      out.push({page: pi + 1, col: e.className || e.tagName, text: e.textContent.slice(0, 60),
                ok: b.left >= P.left - tol && b.right <= P.right + tol && e.scrollWidth <= e.clientWidth + 1, over: []});
    });
    // P2, text: every word of the text outside the figures (headings, the question table, the notes, the footer) inside the
    // content box of its column (a cell of a table, else the nearest block) and inside the page
    const colOf = el => {
      for (let e = el; e && e !== pg; e = e.parentElement) {
        const d = getComputedStyle(e).display;
        if (e.tagName === 'TD' || e.tagName === 'TH' || ['block', 'list-item', 'table-cell', 'flex', 'grid'].includes(d)) return e;
      }
      return pg;
    };
    const tw = document.createTreeWalker(pg, NodeFilter.SHOW_TEXT,
      {acceptNode: n => (n.parentElement && n.parentElement.closest('svg, style, title')) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT});
    const cols = new Map();
    for (let n = tw.nextNode(); n; n = tw.nextNode()) {
      const col = colOf(n.parentElement);
      if (!cols.has(col)) {
        const cs = getComputedStyle(col), cr = col.getBoundingClientRect();
        cols.set(col, {i: cols.size, lines: new Set(), L: cr.left + parseFloat(cs.paddingLeft) + parseFloat(cs.borderLeftWidth),
                       R: cr.right - parseFloat(cs.paddingRight) - parseFloat(cs.borderRightWidth),
                       name: (col.tagName + (col.className ? '.' + col.className : '')).toLowerCase()});
      }
      const c = cols.get(col);
      const re = /\\S+/g;
      let m;
      while ((m = re.exec(n.data))) {
        const rg = document.createRange();
        rg.setStart(n, m.index);
        rg.setEnd(n, m.index + m[0].length);
        for (const b of rg.getClientRects()) {
          if (b.width === 0) continue;
          c.lines.add(Math.round(b.top));
          const ok = b.left >= c.L - tol && b.right <= c.R + tol && b.left >= P.left - tol && b.right <= P.right + tol;
          if (!ok) out.push({page: pi + 1, col: c.name, text: m[0], ok: false, line: true,
                             over: [c.L - b.left, b.right - c.R].map(x => Math.round(x * 10) / 10)});
        }
      }
    }
    let nl = 0;
    cols.forEach(c => { nl += c.lines.size; });
    out.push({page: pi + 1, col: 'text', text: '', ok: true, lines: nl});
  });
  return out;
}"""


def check_sheet_layout(html_paths, required=True):
    """P2: every label of the report sheet lies inside its column (the SVG of its panel or of the band scale) and inside
    the page; P2, text (Johan's review of f447220, 2026-11-22): every word of the text outside the figures (headings, the
    question table, the notes and the footer) lies inside the content box of its column (a cell of a table, else the
    nearest block, without its padding) and inside the page. Measured in Chromium (Playwright) on the HTML that is
    printed, A4 width. C38 (v1.6.0): no two labels of a panel, and no two band labels of the band scale, overlap.
    Returns (failures, lines). Without Playwright or its browser: with required=False (a run without
    a PDF), (0, a line saying the check was not run); with required=True, the error."""
    out = []
    p = out.append
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        if required:
            raise
        return 0, ["7. layout: not checked (Playwright is not installed)"]
    fails = 0
    with sync_playwright() as pw:
        try:
            b = pw.chromium.launch()
        except Exception as e:                                       # noqa: BLE001
            if required:
                raise
            return 0, [f"7. layout: not checked (no browser: {str(e).splitlines()[0][:80]})"]
        pg = b.new_page()
        pg.emulate_media(media="print")
        for path in html_paths:
            pg.goto("file://" + os.path.abspath(path))
            rows = pg.evaluate(LAYOUT_JS)
            labels = [r for r in rows if not r.get("line") and "lines" not in r and not r.get("overlap")]
            nlines = sum(r["lines"] for r in rows if "lines" in r)
            bad = [r for r in rows if not r["ok"]]
            n_over = sum(1 for r in bad if r.get("overlap"))
            for r in bad[:20]:
                if r.get("overlap"):
                    p(f"   LABELS OVERLAP page {r['page']} {r['col']}: {r['text'][:70]!r} by {r['over']} px (width, height)")
                elif r.get("line"):
                    p(f"   TEXT OUTSIDE page {r['page']} {r['col']}: {r['text'][:50]!r} by {r['over']} px (left, right)")
                else:
                    p(f"   LABEL OUTSIDE page {r['page']} {r['col']}: {r['text'][:50]!r} by {r['over']} px (left, right, top, bottom)")
            fails += len(bad)
            p(f"7. layout, {os.path.basename(path)}: {n_over} pairs of labels that overlap in a panel or the band scale "
              f"(C38); {len(labels)} labels and {nlines} lines of text inside their column and the page, "
              f"{len(bad) - n_over} outside")
        b.close()
    return fails, out


WORDING_VERBS = re.compile(r"\b(?:arose|arise|arises|arisen|occurred|lived|happened)\b", re.I)


def wording_words(spec):
    """C18: the words of the spec that the generators build sentences on, as (word, what it is): the unit, the case
    words of every outcome, the area, the period (singular and plural), each sociodemographic dimension and their
    compound (sex-age)."""
    out = []
    u = spec.get("units") or {}
    out += [(u.get("singular"), "unit"), (u.get("plural"), "unit")]
    for o in spec.get("outcomes") or []:
        cw = o.get("case_words") or {}
        out += [(cw.get("singular"), "case word"), (cw.get("plural"), "case word")]
    out += [(spec["area"]["label"], "area"), (spec["area"]["plural"], "area")]
    per = spec.get("period") or {}
    out += [(w_, "period") for w_ in specmod.period_words(spec)]
    dl = [d.get("label", d.get("name")) for d in spec.get("sociodemographic") or []]
    out += [(x, "dimension") for x in dl] + [("-".join(dl), "dimension")]
    seen, res = set(), []
    for w, what in out:
        if w and w.lower() not in seen:
            seen.add(w.lower())
            res.append((w, what))
    return res


# C19: the fixed plurals that the generators write after a count, with their singulars
FIXED_PLURALS = {"strata": "stratum", "cells": "cell", "tables": "table", "components": "component",
                 "replicates": "replicate", "periods": "period", "areas": "area", "individuals": "individual",
                 "cases": "case", "combinations": "combination", "outcomes": "outcome", "versions": "version",
                 "flags": "flag", "rows": "row", "values": "value", "labels": "label", "keys": "key", "files": "file",
                 "records": "record", "categories": "category", "dimensions": "dimension", "handlings": "handling",
                 "deviations": "deviation", "differences": "difference", "pairs": "pair", "examples": "example",
                 "stratum-periods": "stratum-period", "area-periods": "area-period", "non-cases": "non-case"}
COUNT_ONE_STOP = {"of", "the", "in", "and", "or", "to", "from", "by", "with", "for", "at", "on", "was", "were", "is",
                  "are", "a", "an", "than", "more", "fewer", "least", "each", "every", "per", "as", "that", "which",
                  "it", "its", "their", "not", "no", "times", "x"}


def plural_words(spec):
    """C19: {plural: singular} of the spec, of its combinations of the area or a stratum with the period (in the words
    of the spec and the generic ones), and of the fixed plurals of the generators. A word whose plural is its singular
    is left out."""
    out = dict(FIXED_PLURALS)
    per = spec.get("period") or {}
    P, Pp = specmod.period_words(spec)
    pairs = [((spec.get("units") or {}).get("singular"), (spec.get("units") or {}).get("plural")),
             (spec["area"]["label"], spec["area"]["plural"]), (P, Pp)]
    pairs += [((o.get("case_words") or {}).get("singular"), (o.get("case_words") or {}).get("plural"))
              for o in spec.get("outcomes") or []]
    A = spec["area"]["label"]
    pairs += [specmod.combination(A, P, Pp), specmod.combination("stratum", P, Pp),
              specmod.combination(A, "period", "periods"), specmod.combination("stratum", "period", "periods")]
    for sg, pl in pairs:
        if sg and pl and sg.lower() != pl.lower():
            out[pl.lower()] = sg.lower()
    return out


def cross_section_patterns(spec):
    """C19: with one period, the words for the combination of the area or a stratum with the period, and the anomaly
    rule, as (pattern, what)."""
    per = spec.get("period") or {}
    P, Pp = specmod.period_words(spec)
    pw = "|".join(re.escape(x) for x in sorted({P, Pp, "period", "periods"}, key=len, reverse=True))
    out = []
    for first in (spec["area"]["label"], "stratum"):
        f = re.escape(first)
        out.append((rf"\b{f}-(?:{pw})\b", f"{first} and the period"))
        out.append((rf"\bcombinations? of {f} and (?:{pw})\b", f"{first} and the period"))
    out.append((r"\banomal(?:y|ies)\b", "the anomaly rule"))
    return out


def check_wording(spec, text, strata=(), set_aside=()):
    """C18 (Johan's review of 65c3feb, 2026-11-22): no generated sentence depends on what a word of the spec names. A
    case or unit word names an event in some specs (long wait, event, contact) and a person in others (user,
    individual); a word may begin with a vowel; a category text may be a noun (men) or a qualifier (with high income,
    in group 1). Fails on
      ARTICLE      "a" or "an" directly before a word of the spec ("the risk of a event", "a income pattern");
      PATTERN      the patterns of the review: "the risk of a", "in a <dimensions> pattern", "<units> without" (with
                   "without a <case word>" under ARTICLE) and the verbs that presuppose an event or a person (arose,
                   occurred, lived, happened); and "<units> with <case words>", "<units> were <case words>";
      STRATUM      a preposition or a verb directly before the words of a stratum (strata: the words of every
                   stratum, R.words), which stand in parentheses or after a comma ("largest for in group 1"); from
                   v1.4.0 (W1) "for" may stand before words that do not begin with a preposition ("largest for women
                   aged 0–17"), and no preposition before words that do ("largest for with high income");
      PLURAL       a plural formed from a word of the spec by adding an s where the spec gives another plural
                   ("censuss"), and "every <plural>";
      LABEL        an outcome label lower-cased where it holds a capital after its first letter ("private gp choice");
      HYPHEN       a hyphen that joins a word of the spec of more than one word to another word ("sex-age group-income",
                   "European country-census"; Johan's review of f447220, 2026-11-22);
      CROSS-SECTION  with one period, a word for the combination of the area or a stratum with the period, in the words
                   of the spec or the generic ones ("area-tables", "stratum-periods", "combinations of European country
                   and census"), or the anomaly rule (C19; v1.0.1, request 1);
      COUNT ONE    the count 1 before a plural, with at most two other words between them ("1 stratum-months",
                   "1 sociodemographic strata"; C19; v1.0.1, request 2): the plurals of the spec and of its combinations,
                   and the fixed plurals of the generators (FIXED_PLURALS).
      COUNT POSSESSIVE  (C36, v1.6.0) in the clauses of the benchmark met by the groups ("<n> met it by <its|their>",
                   "and <n> by", "and <n> of the ... by"), a count of zero written as a digit, and a possessive that
                   does not follow the rule of the clause: "none" and 1 take "its", 2 or more "their".
    Run by tests/wording/test_wording.py on the full report, the report sheet and the data report rendered with the
    words of every test spec, and by tests/planted_errors on planted errors and a clean control. It is not run on an
    analysis: a word of a spec may coincide with a fixed word of the text (a unit called "share"), which the rules
    above cannot tell apart. set_aside: texts that the user wrote in the spec and the generators copy (a definition,
    a title), removed before the rules apply. Returns (failures, lines)."""
    found = []
    flat = re.sub(r"\s+", " ", text)
    for x in sorted({re.sub(r"\s+", " ", str(y)).strip() for y in set_aside if str(y).strip()}, key=len, reverse=True):
        flat = flat.replace(x, " | ")
    words = wording_words(spec)

    def hit(kind, m, what=""):
        a, b = max(0, m.start() - 40), min(len(flat), m.end() + 40)
        found.append(f"{kind}{(' (' + what + ')') if what else ''}: ...{flat[a:b]}...")
    for w, what in sorted(words, key=lambda x: -len(x[0])):
        for m in re.finditer(r"\b(?:a|an)\s+" + re.escape(w) + r"\b", flat, re.I):
            hit("ARTICLE", m, f"{what} '{w}'")
    for m in re.finditer(r"\brisk of an?\b", flat, re.I):
        hit("PATTERN", m, "the risk of a")
    dl = [d.get("label", d.get("name")) for d in spec.get("sociodemographic") or []]
    for dimw in {"-".join(dl), *dl}:
        for m in re.finditer(r"\bin (?:an? )?" + re.escape(dimw) + r" patterns?\b", flat, re.I):
            hit("PATTERN", m, "in a <dimension> pattern")
    for m in WORDING_VERBS.finditer(flat):
        hit("PATTERN", m, "a verb that presupposes an event or a person")
    units = [w for w, what in words if what == "unit"]
    cases = [w for w, what in words if what == "case word"]
    for u in units:
        for m in re.finditer(r"\b" + re.escape(u) + r"\s+without\b", flat, re.I):
            hit("PATTERN", m, "<units> without")
        for c in cases:
            for m in re.finditer(r"\b" + re.escape(u) + r"\s+with\s+(?:an?\s+|the\s+)?" + re.escape(c) + r"\b", flat, re.I):
                hit("PATTERN", m, "<units> with <case words>")
            for m in re.finditer(r"\b" + re.escape(u) + r"\s+(?:were|was|are|is)\s+(?:an?\s+)?" + re.escape(c) + r"\b", flat, re.I):
                hit("PATTERN", m, "<units> were <case words>")
    from hub.report_sheet import starts_with_preposition                                 # W1 (v1.4.0)
    for s in sorted({str(x) for x in strata}, key=len, reverse=True):
        before = (r"(?:in|among|for|is|was|were|of|by|to|from|at|with)" if starts_with_preposition(s, "en")
                  else r"(?:in|among|is|was|were|of|by|to|from|at|with)")         # "for <women aged 0–17>" (W1)
        for m in re.finditer(r"\b" + before + r"\s+" + re.escape(s) + r"(?![\w–-])", flat):
            hit("STRATUM", m, f"'{s}'")
    pairs = [((spec.get("units") or {}).get("singular"), (spec.get("units") or {}).get("plural")),
             (spec["area"]["label"], spec["area"]["plural"]),
             specmod.period_words(spec)]
    pairs += [((o.get("case_words") or {}).get("singular"), (o.get("case_words") or {}).get("plural"))
              for o in spec.get("outcomes") or []]
    for sg, pl in pairs:
        if not sg or not pl:
            continue
        if pl != sg + "s":
            for m in re.finditer(r"\b" + re.escape(sg + "s") + r"\b", flat):
                hit("PLURAL", m, f"'{sg}s' for '{pl}'")
        if sg != pl:
            for m in re.finditer(r"\bevery\s+" + re.escape(pl) + r"\b", flat):
                hit("PLURAL", m, f"every '{pl}'")
    for o in spec.get("outcomes") or []:
        lab = o.get("label") or ""
        if lab[1:] != lab[1:].lower():
            for m in re.finditer(re.escape(lab.lower()), flat):
                hit("LABEL", m, f"'{lab}' lower-cased")
    for w, what in words:
        if " " in w.strip() and "-" not in w:
            for m in re.finditer(r"(?:\w-" + re.escape(w) + r"\b|\b" + re.escape(w) + r"-\w)", flat, re.I):
                hit("HYPHEN", m, f"{what} '{w}'")
    if specmod.single_period(spec):                                                       # C19, request 1
        for pat, what in cross_section_patterns(spec):
            for m in re.finditer(pat, flat, re.I):
                hit("CROSS-SECTION", m, what)
    plurals = plural_words(spec)                                                          # C19, request 2
    alt = "|".join(re.escape(x) for x in sorted(plurals, key=len, reverse=True))
    one = re.compile(r"(?<![\w.,−+-])1\s+((?:[\w*-]+\s+){0,2}?)(" + alt + r")(?![\w-])", re.I)
    for m in one.finditer(flat):
        between = m.group(1).split()
        if any(w.lower() in COUNT_ONE_STOP or not re.search(r"[a-z]", w, re.I) for w in between):
            continue
        hit("COUNT ONE", m, f"'{m.group(2)}' for '{plurals[m.group(2).lower()]}'")
    for m in COUNT_POSSESSIVE.finditer(flat):                                             # C36 (v1.6.0)
        c, poss = (m.group("c1"), m.group("p1")) if m.group("c1") else (m.group("c2"), m.group("p2"))
        if c == "0":
            hit("COUNT POSSESSIVE", m, "a count of zero written 0, not 'none'")
        elif poss != ("its" if c == "none" or c.replace(",", "") == "1" else "their"):
            hit("COUNT POSSESSIVE", m, f"'{poss}' after '{c}'")
    lines = [f"wording: {len(found)} findings ({len(words)} words of the spec, {len(set(strata))} strata)"]
    lines += ["  " + x for x in found[:40]]
    return len(found), lines


# C36 (v1.6.0, task item 2.1; #9 a, G1, G8, D5): the clauses of the benchmark met by the groups (hub/report_full.py F27)
COUNT_POSSESSIVE = re.compile(r"(?:\b(?P<c1>[\d,]+|none) met it by (?P<p1>its|their)\b)|"
                              r"(?:\band (?P<c2>[\d,]+|none) (?:of the [^.,]*? )?by (?P<p2>its|their)\b)")


SV_DETERMINERS = r"(?:en|ett|den|det|denna|detta|någon|något|ingen|inget|sin|sitt|vilken|vilket|annan|annat|min|mitt|varenda|vartenda)"
SV_DEFINITE = r"(?:en|et|n|t|na|ena|erna|arna|orna|ne)"
SV_GENDERED_AFTER = r"(?:ensam|ensamt|egen|eget|hel|helt|stor|stort|liten|litet|annan|annat|standardiserad|standardiserat|ordnad|ordnat)"
SV_PREPOSITIONS = r"(?:i|bland|för|av|med|hos|till|från|på|vid|om|är|var|var)"


def check_wording_sv(spec, text, strata=(), set_aside=()):
    """C22 (v1.1.0, item 6; the grammar rules approved by Johan at STOP A, 2026-11-23): no fixed word of the Swedish sheet
    assumes what a Swedish word of the spec is. A word of the spec stands only in the forms the spec gives, its base form
    and its indefinite plural, since en and ett nouns (region, län), plurals equal to the singular (län, besök) and words
    of more than one word (lång väntetid) differ in the others. Fails on
      ARTICLE     a determiner that carries a gender (en, ett, den, det, denna, sitt, något, annat ...) directly before a
                  word of the spec ("ett region", "en län");
      DEFINITE    a definite ending added to a word of the spec ("regionen", "länet", "kontakterna"), where the result is
                  not itself a word of the spec;
      GENDER      an adjective that agrees with gender directly after a singular word of the spec ("region ensam", "län
                  standardiserat");
      STRATUM     a preposition or a verb directly before the words of a stratum that begin with a preposition ("för med
                  låg inkomst"); the answer to Question 2 writes "störst för <stratum>" without parentheses (Johan, STOP S
                  of 2026-11-23), which reads correctly where the words of the stratum begin with a noun (kvinnor, män);
      HYPHEN      a hyphen that joins a word of the spec of more than one word to another word;
      COUNT ONE   the count 1 before a plural of the spec or before strata ("1 regioner", "1 strata"), where the plural is
                  not the singular.
    Run by tests/swedish/test_swedish.py on the Swedish sheets of the test specs and of the Swedish word sets, with planted
    errors and clean controls. Returns (failures, lines)."""
    from hub import sv as svmod
    found = []
    flat = re.sub(r"\s+", " ", text)
    for x in sorted({re.sub(r"\s+", " ", str(y)).strip() for y in set_aside if str(y).strip()}, key=len, reverse=True):
        flat = flat.replace(x, " | ")
    W = svmod.Words(spec)
    pairs = [(W.U, W.Up), (W.A, W.Ap), (W.P, W.Pp)] + [(o["sg"], o["pl"]) for o in W.outcome.values()]
    pairs = [(a_, b_) for a_, b_ in pairs if a_ and b_]                 # v1.5.0: design strata has no area word
    singulars = {sg for sg, _ in pairs} | set(W.dims)
    words = singulars | {pl for _, pl in pairs}
    allw = {w.lower() for w in words}

    def hit(kind, m, what=""):
        a, b = max(0, m.start() - 40), min(len(flat), m.end() + 40)
        found.append(f"{kind}{(' (' + what + ')') if what else ''}: ...{flat[a:b]}...")
    for w in sorted(words, key=len, reverse=True):
        for m in re.finditer(rf"\b{SV_DETERMINERS}\s+{re.escape(w)}\b", flat, re.I):
            hit("ARTICLE", m, f"'{w}'")
        for m in re.finditer(rf"\b{re.escape(w)}{SV_DEFINITE}\b", flat, re.I):
            if m.group(0).lower() not in allw:
                hit("DEFINITE", m, f"'{w}'")
        if " " in w.strip():
            for m in re.finditer(r"(?:\w-" + re.escape(w) + r"\b|\b" + re.escape(w) + r"-\w)", flat, re.I):
                hit("HYPHEN", m, f"'{w}'")
    for w in sorted(singulars, key=len, reverse=True):
        for m in re.finditer(rf"\b{re.escape(w)}\s+{SV_GENDERED_AFTER}\b", flat):
            hit("GENDER", m, f"'{w}'")
    for s in sorted({str(x) for x in strata}, key=len, reverse=True):
        if not re.match(rf"{SV_PREPOSITIONS}\b", s):
            continue
        for m in re.finditer(rf"\b{SV_PREPOSITIONS}\s+" + re.escape(s) + r"(?![\w–-])", flat):
            hit("STRATUM", m, f"'{s}'")
    plurals = {pl.lower(): sg for sg, pl in pairs if sg and pl and sg.lower() != pl.lower()}
    plurals["strata"] = "stratum"
    alt = "|".join(re.escape(x) for x in sorted(plurals, key=len, reverse=True))
    for m in re.finditer(r"(?<![\w.,−+-])1\s+(" + alt + r")(?![\w-])", flat, re.I):
        hit("COUNT ONE", m, f"'{m.group(1)}' for '{plurals[m.group(1).lower()]}'")
    lines = [f"Swedish wording: {len(found)} findings ({len(words)} Swedish words of the spec, {len(set(strata))} strata)"]
    lines += ["  " + x for x in found[:40]]
    return len(found), lines


def check_period_count(R, spec, text):
    """C20 (v1.1.0, item 4): the sentence of the section Checks on the periods counts the periods of the analysis
    (<o>.build.n_periods_in_analysis of the first outcome) and, where the source holds more, names the periods of the
    source after them: "(1 of the 4 quarters of the source)"; where the source holds exactly the periods of the analysis,
    "(13 months)". Fails on any other count, as v1.0.1 wrote "(4 quarters)" for one analysed quarter of four. Run by
    tests/wording/test_wording.py, with a planted error and a clean control. Returns (failures, lines)."""
    per = spec.get("period") or {}
    P, Pp = specmod.period_words(spec)
    n = int(R.S[f"{spec['outcomes'][0]['alias']}.build.n_periods_in_analysis"]["value"])
    ns = int(R.S["periods.n"]["value"])
    flat = re.sub(r"\s+", " ", text)
    pw = "|".join(re.escape(x) for x in sorted({P, Pp}, key=len, reverse=True))
    found = list(re.finditer(rf"\bThe (?:{pw}) of the analysis (?:is that|are those) of the specification \(([^()]*)\)", flat))
    word = lambda c: P if c == 1 else Pp
    want = f"{K.n0(n)} {word(n)}" if n == ns else f"{K.n0(n)} of the {K.n0(ns)} {word(ns)} of the source"
    bad = [m.group(1) for m in found if m.group(1) != want]
    lines = [f"period count: {len(found)} sentences, expected ({want}), {len(bad)} wrong"]
    lines += [f"  PERIOD COUNT: ({b}) for ({want})" for b in bad]
    if not found:
        lines.append("  PERIOD COUNT: no sentence on the periods of the analysis")
    return len(bad) + (0 if found else 1), lines


def check_period_range(R, spec, texts, key_rows=()):
    """C20, v1.2.0, item 5: the periods named where a report describes the analysis are those of the analysis. texts:
    (label, text, lang) of the report sheets (their text, without tags), the full report and the lines of Figure 1;
    key_rows: (label, rows) of their keys files (key, section). Fails on a range of periods ("X to Y", "X till Y") other
    than the first and last period of the analysis, on a count of pooled periods other than theirs, on a period of the
    source outside the analysis named in the text, and on a key periods.first or periods.last written in a report, or
    periods.n outside the section Checks. Returns (failures, lines)."""
    per = spec.get("period") or {}
    words = set(specmod.period_words(spec))
    for x in ((per.get("sv") or {}).get("label"), (per.get("sv") or {}).get("plural")):
        if x:
            words.add(x)

    def rend(key, lang):
        return R.render(key, "period", lang)[0]
    n = int(R.S["periods.analysis_n"]["value"])
    found, n_ranges, n_counts = [], 0, 0
    for label, text, lang in texts:
        flat = re.sub(r"\s+", " ", html.unescape(text)).replace("\u00a0", " ")
        a, b = rend("periods.analysis_first", lang), rend("periods.analysis_last", lang)
        sf, sl = rend("periods.first", lang), rend("periods.last", lang)
        names = sorted({a, b, sf, sl}, key=len, reverse=True)
        alt = "|".join(re.escape(x) for x in names)
        conj = "till" if lang == "sv" else "to"
        for m in re.finditer(rf"({alt}) {conj} ({alt})", flat):
            n_ranges += 1
            if (m.group(1), m.group(2)) != (a, b):
                found.append(f"PERIOD RANGE ({label}): {m.group(0)!r} for {a} {conj} {b}")
        pw = "|".join(re.escape(w) for w in sorted(words, key=len, reverse=True))
        pooled = "sammanslagna" if lang == "sv" else "pooled"
        for m in re.finditer(rf"(?<![\w.,])(\d[\d  ]*) (?:{pw}) {pooled}\b", flat):
            n_counts += 1
            if int(re.sub(r"\D", "", m.group(1))) != n:
                found.append(f"PERIOD COUNT ({label}): {m.group(0)!r} for {n} of the analysis")
        inside = {_rend_period(p, lang) for p in (spec.get("period") or {}).get("periods") or []}
        for x in sorted({sf, sl} - inside):
            if re.search(rf"(?<![\w-]){re.escape(x)}(?![\w-])", flat):
                found.append(f"SOURCE PERIOD ({label}): {x!r}, a period of the source outside the analysis")
    for label, rows in key_rows:
        for r in rows:
            k = r.get("key", "")
            if k in ("periods.first", "periods.last") or (k == "periods.n" and r.get("section") != "Checks"):
                found.append(f"SOURCE KEY ({label}): {k} written in the section {r.get('section', '')!r}")
    lines = [f"period range: {len(texts)} texts, {n_ranges} ranges and {n_counts} counts of pooled periods, "
             f"{len(found)} findings"] + ["  " + x for x in found[:20]]
    return len(found), lines


def _rend_period(p, lang):
    """A period of the spec as the reports write it (hub/keys.py, spec period)."""
    s = str(p)
    if re.fullmatch(r"\d{4}-\d{2}", s):
        return f"{K.month_name(s[5:7], lang)} {s[:4]}"
    return s


# ---- the figures --------------------------------------------------------------------------------------------------------
def small_expected(R, spec, fig):
    """The keys (ending in .n) of the strata below settings.small_stratum that figure fig must record (C12)."""
    small = spec["settings"]["small_stratum"]
    base, _, al = fig.partition("_")
    A = R.A
    if base == "figS2":                                                    # C15: a stratum left out by the minn rule
        return {f"arrays.cells.{al}[cntry={c['cntry']};sd={c['sd']}].n" for c in A["cells"][al]
                if c["n"] < small and not c.get("below_minn")}
    if base == "fig3a" and specmod.one_grouping(spec):                    # C30 (v1.5.0): the groups of Figure 3a
        return (set() if specmod.design(spec) == "areas" else
                {f"arrays.sd.{al}[sd={s['sd']}].n" for s in A["sd"][al] if s["n"] < small})
    if base in ("fig3a", "fig3b", "fig3c", "figS1"):
        return {f"arrays.cells.{al}[cntry={c['cntry']};sd={c['sd']}].n" for c in A["cells"][al] if c["n"] < small}
    if base == "fig2":
        return {f"arrays.examples.{al}.fig2.cells[cntry={c['cntry']}].n" for c in A["examples"][al]["fig2"]["cells"] if c["n"] < small}
    if base == "figS9":
        return {f"arrays.re.{o['alias']}.strata[lab={r['lab']}].n" for o in spec["outcomes"]
                for r in (A.get("re") or {}).get(f"{o['alias']}.strata", []) if r["n"] < small}
    return set()


def minn_expected(R, spec, fig):
    """The keys (ending in .n) of the strata below settings.minn that figure fig must record (C15)."""
    from hub.figures.common import MINN_RULE
    base, _, al = fig.partition("_")
    if base not in MINN_RULE:
        return set()
    return {f"arrays.cells.{al}[cntry={c['cntry']};sd={c['sd']}].n" for c in R.A["cells"][al] if c.get("below_minn")}


def check_figures(R, keys_path, spec=None, text=None):
    """The record of the figures (<ID>_figures_keys.csv, hub/figures): every value drawn must equal the stored value
    (repr), and every number printed must equal the key rendered by its spec. With the spec, the strata below
    settings.small_stratum (C12), and with the text of the full report, its sentence on them. Returns (failures,
    lines)."""
    from hub.figures.common import MINN_RULE, SMALL_RULE, minn_sentence, small_sentence
    out = []
    p = out.append
    fails, n_val, n_lab, n_small, n_minn, figs = 0, 0, 0, 0, 0, set()
    with open(keys_path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if spec is not None:
        fails += design_failures(rows, spec, p)                                                  # C30
    small_seen, minn_seen = {}, {}
    n_layout = 0
    for r in rows:
        figs.add(r["figure"])
        if r["spec"] == "layout":                                                            # C37 (v1.6.0)
            n_layout += 1
            if r["written"] != "ok":
                fails += 1
                p(f"   LAYOUT {r['figure']} {r['key'][7:].replace('_', ' ')}: {r['written']}")
            continue
        if r["spec"] == "minn":                                                              # C15
            n_minn += 1
            minn_seen.setdefault(r["figure"], set()).add(r["key"])
            rule = MINN_RULE.get(r["figure"].split("_")[0])
            ok = r["written"] == rule
            if spec is not None:
                ok = ok and R.lookup(r["key"])[0] < spec["settings"]["minn"]
            if not ok:
                fails += 1
                p(f"   STRATUM BELOW MINN {r['figure']} {r['key']}: {r['written']!r}, the rule says {rule!r}")
            continue
        if r["spec"] == "small":
            n_small += 1
            small_seen.setdefault(r["figure"], set()).add(r["key"])
            rule = SMALL_RULE.get(r["figure"].split("_")[0])
            ok = r["written"] == rule
            if spec is not None:
                ok = ok and R.lookup(r["key"])[0] < spec["settings"]["small_stratum"]
            if not ok:
                fails += 1
                p(f"   SMALL STRATUM {r['figure']} {r['key']}: {r['written']!r}, the rule says {rule!r}")
            continue
        try:
            if r["spec"] == "value":
                n_val += 1
                ok = repr(R.lookup(r["key"])[0]) == r["written"]
                got = repr(R.lookup(r["key"])[0])
            else:
                n_lab += 1
                got = R.render(r["key"], r["spec"])[0]
                ok = got == r["written"]
        except (KeyError, ValueError) as e:
            ok, got = False, str(e)
        if not ok:
            fails += 1
            p(f"   FIGURE {r['figure']} {r['key']}|{r['spec']}: drawn {r['written']!r}, the locked file gives {got!r}")
    if spec is not None:
        for fig in sorted(figs):
            want, got = small_expected(R, spec, fig), small_seen.get(fig, set())
            if fig.split("_")[0] in SMALL_RULE and want != got:
                fails += 1
                p(f"   SMALL STRATA {fig}: {len(want - got)} not recorded, {len(got - want)} recorded that the locked file "
                  f"does not give")
        for fig in sorted(figs):
            want, got = minn_expected(R, spec, fig), minn_seen.get(fig, set())
            if fig.split("_")[0] in MINN_RULE and want != got:
                fails += 1
                p(f"   STRATA BELOW MINN {fig}: {len(want - got)} not recorded, {len(got - want)} recorded that the locked "
                  f"file does not give")
    if text is not None and spec is not None:
        sent = small_sentence(spec, [f.split("_")[0] for f in figs])
        if sent and sent not in text:
            fails += 1
            p(f"   SMALL STRATA: the full report does not hold the sentence written from the rule: {sent!r}")
        p(f"   the sentence on the small strata: {'found' if sent in text else 'NOT found'}")
        if any(c.get("below_minn") for cs in R.A["cells"].values() for c in cs):                 # C15
            sent = minn_sentence(spec, [f.split("_")[0] for f in figs])
            if sent and sent not in text:
                fails += 1
                p(f"   STRATA BELOW MINN: the full report does not hold the sentence written from the rule: {sent!r}")
            p(f"   the sentence on the strata below minn: {'found' if sent in text else 'NOT found'}")
    p(f"figures: {len(figs)} figures, {n_val} values drawn, {n_lab} labels printed, {n_small} small strata and {n_minn} "
      f"strata below minn checked, {n_layout} checks of the layout, {fails} failures")
    p("RESULT: " + ("PASS" if fails == 0 else f"FAIL ({fails})"))
    return fails, out


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check of a text against the locked results and its keys file")
    ap.add_argument("--results", required=True)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--text", help="a Markdown text with its --keys file")
    ap.add_argument("--keys", help="the keys file of the text or of the sheet")
    ap.add_argument("--sheet", nargs="+", help="the HTML of a report sheet, checked with --keys (its keys file)")
    ap.add_argument("--figures", help="the record of the figures, <ID>_figures_keys.csv (with --text, the sentence on the "
                                      "small strata is checked too)")
    ap.add_argument("--ris", default=None)
    ap.add_argument("--write-context", default=None)
    ap.add_argument("--references", action="store_true", help="also check every reference to a table or figure (C24)")
    ap.add_argument("--full-report", action="store_true", help="the text is the full report of the package: also check "
                    "its references (C24) and its sentences on the sensitivity analyses (C25)")
    a = ap.parse_args(argv)
    spec = specmod.load(a.spec, data=False)              # v1.3.0, D6: the check of a text reads no data
    with open(a.results, encoding="utf-8") as f:
        R = K.Results(json.load(f), spec)
    if a.figures:
        text = None
        if a.text:
            with open(a.text, encoding="utf-8") as f:
                text = f.read()
        fails, lines = check_figures(R, a.figures, spec, text)
        print("\n".join(lines))
        return 1 if fails else 0
    if a.sheet:
        fails, lines = check_sheet(R, spec, a.sheet, a.keys)
        print("\n".join(lines))
        return 1 if fails else 0
    with open(a.text, encoding="utf-8") as f:
        text = f.read()
    with open(a.keys, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    from hub import report_full
    fails, lines = check(R, spec, text, rows, a.ris, a.write_context, formulas=report_full.formula_strings(R, spec))
    extra = []
    if a.references or a.full_report:
        extra.append(check_references(text, spec))                                            # C33
    if a.full_report:
        extra.append(check_sensitivity_text(R, spec, text))
        extra.append(check_one_grouping(spec, text))                                          # C32
    for fl_, ln_ in extra:
        fails += fl_
        lines = [x for x in lines if not x.startswith("RESULT")] + ln_ + ["RESULT: " + ("PASS" if fails == 0 else f"FAIL ({fails})")]
    print("\n".join(lines))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
