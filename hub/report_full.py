"""
hub/report_full.py: the full analysis report, <ID>_full_report.md and <ID>_full_report.docx, with its keys file
<ID>_keys.csv.

Sections (build prompt, full report): analysis summary; data and strata; methods; results by the six questions of the
ESS preprint, per outcome; sensitivity analyses; checks; tables in the structure of ESS Tables 1 to 6 and the
supplementary tables (hub/tables.py) with the figures (hub/figures); analyst notes (empty in the template, filled in
stage 3 from a passage written with keys, --notes); provenance; references.

Every number is written as a key {key|spec} of the locked results file and rendered by
hub/write_with_keys.render_passage(), which records one row per key in <ID>_keys.csv (key, spec, written, section,
context). The descriptive statements that depend on a value (bands, larger or smaller, raised or lowered, above or at
chance, the largest of CCI, G and CMI, whether a pair of strata is formed) are chosen by rules in this program from
stored values; no number is computed here. Formulas are written as formula spans (hub/tables.py). The terms are
those of the ESS preprint: coAUC, coAUC*, coAUC*EAR, area ARD*, shared stratum ARD component (δ), stratum ARD
modification component (γ). The report must pass hub/check_report.py with 0 failures before delivery.

Starts from review/make_review_VT.py (VT package v1.9.1), the review document of the ESS-faithful VT rebuild.
Adaptations (each change from the VT program):
  F1. The sections of the build prompt in place of the review document of VT (open items for the authors, fidelity
      checks, the ESS crosswalk, the tables and figures in the order of the ESS article, the SI-8 appendix).
  F2. Text and tables written through keys and recorded in the keys file (VT: formatted with lib/vtfmt.py, not
      recorded); the answers to the six questions are new, written by rules in code after Section 3 of the ESS
      preprint and the wording rules of the report sheet (hub/report_sheet.py).
  F3. The figure captions of VT generalised with the words of the spec and written through keys; the figures of
      hub/figures (VT: the PNG files of SI-6_Figures).
  F4. Output Markdown and Word (python-docx) in place of HTML and PDF; the open items in square brackets, the
      crosswalk with the ESS article v1.23, the version comparison and the SI-8 additions of VT are removed.
  F5. Wording of the step 4 STOP (Johan, 2026-11-21): Question 2 names the stratum that differs from the top stratum
      only in the twin dimension, not "rule D5"; the changes of the sensitivity analyses with one decimal, the
      precision of the values whose differences they are; a largest difference of the checks with the fewest decimals,
      from 2 to 4, that show a digit other than zero (dmax(); "by at most 0.00 points" before); the caption of Figure 2
      starts "Figure 2, <outcome>." as those of Figures 3a to S2, so that the outcome label keeps its capital after
      the figure number and not after a comma inside a sentence.
  F6. The heading of Question 2 takes its words from the spec: "Do the <areas> only shift the share of <plural case
      words>, ..." when the outcomes share their case words, else "the level of the outcome" (q2_level()).
  F7. Strata below settings.minn and below settings.small_stratum (P7, Johan, 2026-11-21). The data section states for
      each outcome, by rule from keys, how many strata hold fewer than minn individuals and which measures leave them
      out (those that give every stratum the same weight, as in the engine) and which keep them (those that count
      individuals), and how many hold fewer than small_stratum and where they are not drawn or not counted (Figure 3a,
      the strip plots of the report sheet, the range of stratum shares of Question 1, the most evident modification
      components of Question 2). Question 1 gives that range, among the strata with at least small_stratum individuals,
      as the ESS text does. The methods give the rule of the engine and, where a stratum is below minn, the sentence of
      hub/figures/common.minn_sentence(). The counts of modification components (Question 2, Figure 3c) and of
      deviations from the EAR (Figure 3b) are out of K_std, the strata that have them.
  F8. The benchmark of an outcome (spec outcomes[].benchmark, R15 of hub/build_results.py): the data section states it,
      its source and, where it was stated for the published direction, that value and its conversion; Question 1
      compares it with the overall share (met or not, and by how many points) and gives how many areas meet it by
      their crude share and by their EAR, and how many A-SD strata by their share.
  F9. Question 2 without a pair says that the first dimension is "not binary" in place of "has more than two
      categories", a number word that the check of the full report refuses (found by tests/minn/test_minn.py, the first
      spec of the tests whose first dimension has more than two categories).
  F10. With one period (a cross-section), as on the report sheet (S8): the data section leaves out "The <periods> are
      pooled, ..." and closes the count of the strata with "from a single <period>" in place of "1 <periods> pooled"
      (found in the golden Malmö report: "1 tables pooled"). With every area-period reported, it writes "All n
      <area>-<periods> were reported" in place of "Of the n <area>-<periods>, 0 were not reported".
  F11. No article, verb or construction depends on what a word of the spec names (Johan's review of 65c3feb,
      2026-11-22): a case or unit word names an event in some specs (long wait, event, contact) and a person in others
      (user, individual), and a word may begin with a vowel. an(), which chose "a" or "an" by the first letter, is
      removed: "The strata added up to the published margin in x of the y <area>-<periods> where every cell was visible"
      and, in the caption of Figure 3a, "a dot for each <area>". Questions 3, 5 and 6 name the cases and the non-cases:
      "the <case words> were in strata whose share was on average x points higher than that of the strata of the
      non-cases" (Tjur), "separated the <case words> from the non-cases", "Of the <case words>, x% were in strata
      classified as low risk" and "Of the non-cases, x% were in strata classified as high risk", in place of "the <units>
      with <case words> lived in", "classified the <units> with <case words>", "arose in" and "Of the <units> without a
      <case word>, x% lived in". The data section says that the sample "holds n <units> and counts c <case words>", not
      "n <units> with c <case words>". The words of a stratum stand in parentheses where a sentence would otherwise
      put a preposition or a verb before them ("largest in the stratum (...)", "Its pair, which differs from it only
      in <dimension>, is the stratum (...)", "in the stratum (...) in <areas>"), since the category text of a spec may
      be a noun ("men") or a qualifier ("with high income", "in group 1"). The coAUC "counts every <unit> once" with
      the singular of the spec, not the plural without its last s. The plural of the period word is that of the spec
      (period.plural, V7 of hub/spec.py). The area and the dimensions are listed with "and" before the last ("the
      combinations of area and group" with one dimension, where "area, group" before).
  F12. The combinations of the area and the period, and of a stratum and the period, are named by hub/spec.py
      combination() (V8): "region-months" and "stratum-months" where the words are single words, "combinations of
      European country and census" where a word has more than one word (Johan's review of f447220, 2026-11-22).
      Found with it: a count of one takes the singular in "raised the level of 1 area" (Question 1, known-equal
      synthetic spec; was "1 areas") and in the checks, "The table of the analysis is that of the specification (1
      table)" (was "The tables ... (1 tables)").
  F13. v1.0.1, request 1 (Johan, STOP A of 2026-11-23): with one period, the data section leaves out the sentence on
      the area-periods reported ("All 25 area-tables were reported", golden Malmö) and the paragraph of the anomaly rule,
      which cannot flag with one period (rule a of hub/spec.py V9); the masked cells and the additivity are counted in
      areas and strata (rule b).
  F14. v1.0.1, request 2: every count before a fixed plural takes the singular after a count of one (pl()), in the
      text, the tables and the captions ("in 1 stratum-month in 1 region-month, 1 individual").
  F15. v1.1.0, item 4 (the known defect of v1.0.1): the check of the periods in the section Checks counts the periods of
      the analysis (<o>.build.n_periods_in_analysis) and names the periods of the source after them where the source
      holds more: "The quarter of the analysis is that of the specification (1 of the 4 quarters of the source)", where
      v1.0.1 wrote "(4 quarters)"; "(13 months)" where the source holds exactly the periods of the analysis. v1.2.0,
      item 5: the other period words of the full report, the captions of Tables 1 and 6 (hub/tables.py T15) and Figure 1
      (L9), name the periods of the analysis, not those of the source; the periods of the source are named only here and
      in the data report.
  F16. v1.2.0, item 4 (Johan, STOP A of 2026-11-24): for an outcome that declares units outside the stratum grid
      (outcomes[].outside_grid), the data section states their units, cases and share of the published total, the
      <area>-<periods> (with one period, the areas) that hold them, that they are not analysed, and the meaning and
      source that the specification gives; the sentence on the additivity names the <area>-<periods> whose margin also
      counts them. Table B says that the published series counts them, and Figure 1 shows them among the units left out.
  F17. v1.3.0, D1 and A2 (task of 2026-11-24, review of STOP A): the sentences on masked cells and sensitivity analyses
      are decided per outcome from the locked rows of the sensitivity analyses: the paragraph "Masked cells" of the
      Methods says that no cell was masked and that the handlings of the specification were not run, names the outcomes
      without masked cells apart, and names Table SI-3 only where it is written; "Data and strata" says that the masked
      units are allocated or dropped in the sensitivity analyses only where a handling of them was run; the section
      "Sensitivity analyses" says that the specification defines none only where it defines none. With one period, H5 and
      H6 drop the same areas and are named together (B5, answer 5 of STOP A).
  F18. v1.3.0, D2 and A1: a table or figure is named only where the report holds it: Figure 3c (level publication) and
      Table 3 (example areas) in Question 2, Table B (more than one period) in "Data and strata". hub/check_report.py
      check_references() checks every reference of the full report.
  F19. v1.3.0, S1, S2, Q3 and Q4 (Johan, STOP A of 2026-11-24): the Analysis summary states the status of the analysis,
      the delivery that a rerun replaces with what changed, and each area-period left out on the user's decision with its
      reason and source; "Data and strata" states the known breaks of the source (each event with its source, its areas
      and its first period, reported and not acted on) and the area-periods left out, with their reason and source and,
      for each outcome, their units and cases; the Provenance names the delivery replaced. Every text comes from the
      specification through a key.
  F20. v1.4.0, the known defect B3 of v1.2.0 and v1.3.0: where the hub built the totals (build.margins strata or
      records: margins.generate, or the microdata reader), "Data and strata" says so in place of the sentence on the
      additivity with the published margin, which then tests nothing, and the left-out area-periods are counted against
      the built totals, not called published.
  F21. v1.4.0, Q1: "Data and strata" gives, after the rule of the counts, the count of area-periods flagged by the rule on
      the share of cases with its limits (meta.settings.anomaly_share), and the level shifts flagged at the known breaks.
  F22. v1.4.0, W2: with units.person false, the first paragraph of the Methods says that the counts are of the unit,
      not of persons.
  F23. v1.4.0, J5: "Data and strata" gives each default rule of the request that the analysis chat applied
      (rules_applied), with what it did and its case quoted from the specification (C29).
Unchanged: the order of the tables and figures within each part (Table 1, Figure 1, Figure 2, Tables 2 to 6,
Figures 3a to 3c, SI-A, SI-B, S4 Text, SI-3, SI-5).

  F24. v1.5.0 (D15): an outcome whose analysed case is the complement of the published count (case_from complement)
      says so once, in its definition in the Analysis summary, with the denominator and the published count named from
      the specification.
  F25. v1.5.0 (task item c; D5 of the plan): the designs with one grouping are written by ReportOne: Questions 1, 3, 5
      and 6 for the groups, Questions 2 and 4 with the sentence of NOT_APPLICABLE (USER, decision 3), the sections Data
      and strata, Methods, Sensitivity analyses and Checks for one grouping, and the tables and figures that apply (Tables
      1, 4, 5 and 6, Table A in design areas, Tables B, SI-3, SI-5 and S1, Figures 1, 3a and S9). The caption of Figure S9
      puts no article before the word of the groups (review of STOP B of v1.5.0, F1).
  F26. v1.6.0 (task item 1.3; #9 b, D4 and D19 of the plan, F1 of round 2): a quoted text of the specification inside
      a sentence of "Data and strata" (the reason, the event and the meaning, each with its source, the case of a rule
      of the request, and the source of the benchmark) gets its full stop only where it lacks one (stop()). The
      benchmark is written "The benchmark is a share of <cases> of at most <x>, met at or below it. Source of the
      benchmark: <text>", so that the wording does not depend on how the text begins; before, a source that began with
      a capital read "from The benchmark of the article", and one that ended with a full stop gave two (C35).
  F27. v1.6.0 (task item 2.1; #9 a, G1, comment 1 of #9, G8, D5): the benchmark met by the groups in Question 1 is
      written clause by clause by one rule (none_or(), its()): a count of zero "none" with "its", a count of one with
      "its", two or more with "their" ("Of the 21 regions, none met it by its crude share and 2 by their EAR, and none
      of the 336 A-SD strata by its share."); before, every count took "their" and zero was written 0.
  F28. v1.6.0 (task item 2.3; comment 1 of #9, D6): the date of a source read from a published PDF (source.pdf_table)
      is "downloaded", of every other source "extracted" (hub/spec.py source_verb()), in the Analysis summary and the
      captions. The purpose, the direction, the legal status, the licence, the changes of a rerun and the label of the
      group of areas get their full stop only where they lack one (F26, C35).
  F29. v1.6.0 (task item 4.3; chat 2, e; D10): with outcomes[].denominator_definition (V29) the definition of the
      outcome in the Analysis summary adds "Denominator: <text>.", the full stop only where the text lacks one. The
      Methods hold no definition of the outcome, so the sentence stands once.
Run: python -m hub.report_full --spec <spec.yaml> --out <folder> [--notes <notes.md>]
     (after hub/build_results.py and python -m hub.figures)
"""
import argparse
import csv
import html
import json
import os
import re
import sys

from hub import check_report, keys as K, spec as specmod, tables as T, write_with_keys as W
from hub.figures.common import minn_sentence, small_sentence

SENS_NAMES = {"prevalence": "the overall share", "VPC_ASD_crude": "the crude VPC of the A-SD strata",
              "CCI_crude": "the crude CCI", "VPC_ASD_std_uncorr": "the uncorrected VPC* of the A-SD strata",
              "VPC_ASD_std_corr": "the VPC* of the A-SD strata", "VPC_A_std_corr": "the VPC* of the {A}",
              "CCI_std_corr": "the CCI* of the variance components", "AUC": "the coAUC of the A-SD strata",
              "AUC_area": "the coAUC of the {A}", "AUC_s": "the coAUC* of the A-SD strata",
              "AUC_area_ear": "the coAUC*EAR of the {A}", "decomp_CCI": "the CCI", "decomp_G": "G", "decomp_CMI": "the CMI"}
REFERENCES = [
    "Merlo J, Bashir NZ, Rodriguez-Lopez M, Khalaf K, Öberg J, Perez-Vicente R. Describing health inequalities without "
    "distortion: Simple-Means MAIHDA vs Random-Effects MAIHDA. Version 2. medRxiv. 2026. doi:10.64898/2026.08.17.26360592.",
    "Merlo J, Öberg J, Rodriguez-Lopez M, Perez-Vicente R. Inequalities in self-rated health across European Union countries: "
    "a Simple-Means MAIHDA demonstration using the European Social Survey. Version 2. medRxiv. 2026. "
    "doi:10.64898/2026.10.20.26366006.",
    "Merlo J, Wagner P, Leckie G. A simple multilevel approach for analysing geographical inequalities in public health "
    "reports: The case of municipality differences in obesity. Health Place. 2019;58:102145. "
    "doi:10.1016/j.healthplace.2019.102145.",
    "Tjur T. Coefficients of determination in logistic regression models. A new proposal: the coefficient of "
    "discrimination. The American Statistician. 2009;63(4):366-72.",
    "Goldstein H, Browne W, Rasbash J. Partitioning variation in multilevel models. Understanding Statistics. "
    "2002;1(4):223-31.",
    "smaihda, version {engine}. Zenodo. doi:10.5281/zenodo.24404839 (version 1.10.0); all versions "
    "doi:10.5281/zenodo.24404837.",
]


def k(key, spec):
    return T.k(key, spec)


def cap(s):
    return s[:1].upper() + s[1:]


def stop(t):
    """v1.6.0 (task item 1.3; D19 and F1 of the plan): the full stop after a quoted text of the specification, written
    only where the text lacks one, so that a text with or without its own full stop gives one sentence (C35)."""
    return specmod.full_stop(t)


class Report:
    """The report as blocks of templates: (kind, section, content). kind: h1, h2, h3, p, li, table, figure."""

    def __init__(self, R, spec, figures=None, notes=None):
        self.R, self.spec = R, spec
        self.B = T.builder(R, spec)                     # formula spans and tables share one registry (T22: by design)
        self.S = R.S
        self.A, self.Ap = spec["area"]["label"], spec["area"]["plural"]
        self.U = spec["units"]["plural"]
        self.P = spec["period"].get("label", "period")
        self.Pp = specmod.period_words(spec)[1]                  # F11: the plural of the spec (V7)
        self.Usg = spec["units"]["singular"]
        self.AP, self.APp = specmod.area_period(spec)                         # F12: region-month(s), V8
        self.SP, self.SPp = specmod.stratum_period(spec)                      # stratum-month(s)
        self.outs = spec["outcomes"]
        dl = [d["label"] for d in spec["sociodemographic"]]
        self.dimp = " and ".join(dl) if len(dl) <= 2 else ", ".join(dl[:-1]) + " and " + dl[-1]
        al_ = [spec["area"]["label"]] + dl                                    # F11: area and group; region, sex and age
        self.adim = al_[0] if len(al_) == 1 else ", ".join(al_[:-1]) + " and " + al_[-1]
        self.figures = figures or []
        self.notes = notes
        self.blocks = []

    # ---- helpers -------------------------------------------------------------------------------------------------
    def add(self, kind, section, content):
        self.blocks.append((kind, section, content))

    def v(self, key):
        return self.S[key]["value"]

    def share_rule_text(self, b):
        """Q1 (v1.4.0): the rule on the share of cases and the level shifts at the known breaks, with the limits from the
        locked file; the share is compared with the national share of the same period (the review of STOP B)."""
        sa = self.R.res["meta"]["settings"].get("anomaly_share") or {}
        fz = "n" if float(sa.get("z", 0)).is_integer() else "1"
        fm = "n" if float(sa.get("min_pp", 0)).is_integer() else "1"
        t = (f"The rule on the share of cases flags {k(b + 'anomaly_share_flags', 'n')} "
             f"{self.pl(b + 'anomaly_share_flags', self.AP, self.APp)} whose share of {self.cw(b.split('.')[0])}, "
             f"compared with the national share of the same {self.P}, departs from the median of that comparison for the "
             f"{self.A} by more than {k('meta.settings.anomaly_share.z', fz)} standard errors and "
             f"{k('meta.settings.anomaly_share.min_pp', fm)} percentage points, so that a change common to all "
             f"{self.Ap} is not flagged")
        if self.has(b + "level_shifts"):
            t += (f", and {k(b + 'level_shift_flags', 'n')} of the {k(b + 'level_shifts', 'n')} level shifts of that "
                  f"comparison at the known breaks by the same limits")
        return t + ". These flags are reported in the data report, not acted on."

    def built(self):
        """v1.4.0, B3: the origin of the totals where the hub built them ("strata" or "records"), or None where the
        source published them (build.margins)."""
        m = self.S.get("build.margins", {}).get("value", "published")
        return None if m == "published" else m

    def has(self, key):
        return key in self.S and self.S[key]["value"] is not None

    def oi(self, al):
        return next(i for i, o in enumerate(self.outs) if o["alias"] == al)

    def lab(self, al):
        return k(f"spec.outcomes.{self.oi(al)}.label", "t")

    def q2_level(self):
        """The heading of Question 2 (F6, Johan, 2026-11-21, step 4 STOP): "the share of <plural case words>" when every
        outcome of the spec has the same plural case words, else "the level of the outcome". Never the outcome label,
        and never "the level of <case words>", since the case words name a case, not the phenomenon."""
        cw = {o["case_words"]["plural"] for o in self.outs}
        return f"the share of {cw.pop()}" if len(cw) == 1 else "the level of the outcome"

    def dmax(self, key):
        """A largest difference written with the fewest decimals, from 2 to 4, that show a digit other than zero (F5:
        "by at most 0.00 points" said nothing); 4 decimals when the difference is below 0.00005."""
        v = abs(self.v(key))
        return k(key, next((str(d) for d in (2, 3, 4) if round(v, d) != 0), "4"))

    def pl(self, key, singular, plural):
        """The word that follows a stored count: singular for 1, plural otherwise (a rule on the stored value)."""
        return singular if self.v(key) == 1 else plural

    def none_or(self, key):
        """F27 (v1.6.0, task item 2.1; #9 a, G1, G8, D5): a count at the head of a clause, "none" for a count of zero
        and its key otherwise."""
        return "none" if self.v(key) == 0 else k(key, "n")

    def its(self, key):
        """F27: the possessive after a count, "its" for zero ("none") and one, "their" for two or more."""
        return "its" if self.v(key) in (0, 1) else "their"

    def c(self, key, singular, plural):
        """F14: a stored count and the word that follows it, singular for 1 (v1.0.1, request 2)."""
        return f"{k(key, 'n')} {self.pl(key, singular, plural)}"

    def cw(self, al, n="plural"):
        return next(o for o in self.outs if o["alias"] == al)["case_words"][n]

    def sens_tags(self, al):
        """F17 (v1.3.0, D1): the versions of the sensitivity analyses run for an outcome, the locked rows other than H1."""
        return [r["tag"] for r in (self.R.A.get("sensitivity") or []) if r["outcome"] == al and r["tag"] != "H1"]

    def masking_run(self, al):
        """F17: the handlings of the masked cells run for an outcome."""
        mt = list((self.spec.get("masking") or {}).get("sensitivity") or [])
        return [t for t in self.sens_tags(al) if t in mt]

    def drawn(self, fid):
        """F18 (v1.3.0, D2): whether the report holds a figure. With the figures given, from them; else by the rule of
        hub/figures (Figures 3b, 3c, S1, S2 and S9 at level publication only)."""
        if self.figures:
            return any(f[0] == fid for f in self.figures)
        from hub.figures import PUBLICATION_ONLY
        return fid not in PUBLICATION_ONLY or self.spec.get("level") == "publication"

    def has_table3(self):
        """F18: Table 3 is written only with example areas (hub/tables.py table3())."""
        return bool(self.R.A.get("examples"))

    def outlist(self, outs):
        labs = [self.lab(o["alias"]) for o in outs]
        return labs[0] if len(labs) == 1 else ", ".join(labs[:-1]) + " and " + labs[-1]

    # ---- analysis summary ----------------------------------------------------------------------------------------
    def summary(self):
        sec = "Analysis summary"
        sp = self.spec
        self.add("h2", sec, sec)
        src_ = sp["source"]
        items = [f"Analysis: {k('meta.id', 't')}, level {k('meta.level', 't')}.",
                 f"Purpose: {k('spec.purpose', 't')}{stop(sp['purpose'])}",                              # F26
                 f"Source: {k('spec.source.dataset', 't')}, {k('spec.source.url', 't')}, {specmod.source_verb(sp)} "  # F28
                 f"{k('build.extract_date', 'date')}. Legal status: {k('spec.source.legal_status', 't')}"
                 f"{stop(src_['legal_status'])} Licence: {k('spec.source.licence', 't')}{stop(src_['licence'])}"]
        for i, o in enumerate(self.outs):
            items.append(f"Outcome {self.lab(o['alias'])}: {k(f'spec.outcomes.{i}.direction', 't')}{stop(o['direction'])}"
                         + (f" Denominator: {k(f'spec.outcomes.{i}.denominator_definition', 't')}"             # F29 (V29)
                            f"{stop(o['denominator_definition'])}" if o.get("denominator_definition") else "")
                         + (f" The analysed case is the complement of the published indicator: the hub forms it as "     # F24
                            f"{k(f'spec.outcomes.{i}.denominator', 't')} minus {k(f'spec.outcomes.{i}.case', 't')}, the "
                            f"published count, row by row from the numbers read."
                            if specmod.case_from(o) == "complement" else ""))
        items.append(f"Status: {k('spec.status', 't')}.")                                            # F19, S1
        if sp.get("rerun_of"):                                                                       # F19, S2
            items.append(f"Rerun {k('meta.rerun_of.this_run', 't')} of this analysis. It replaces run "
                         f"{k('meta.rerun_of.run', 't')}, delivered {k('meta.rerun_of.delivered', 'date')} with smaihda-hub "
                         f"{k('meta.rerun_of.release', 't')} from the specification of SHA-256 "
                         f"{k('meta.rerun_of.spec_sha256', 't')}. What changed: {k('spec.rerun_of.changes', 't')}"
                         f"{stop(sp['rerun_of']['changes'])}")
        items += self.left_out_items()                                                               # F19, Q4
        items += [f"Toolkit: smaihda-hub {k('meta.toolkit.version', 't')}, commit {k('meta.toolkit.commit', 't')}. Engine: smaihda "
                  f"{k('meta.engine.version', 't')}, commit {k('meta.engine.commit', 't')}.",
                  f"Specification locked {k('meta.spec.locked_at', 'date')}, SHA-256 {k('meta.spec.sha256', 't')}."]
        for it in items:
            self.add("li", sec, it)

    def left_out_items(self):
        """F19 (Q4): each area-period left out on the user's decision, with its reason and source."""
        out = []
        one = specmod.single_period(self.spec)
        whole, done = set(specmod.left_out_areas(self.spec)), set()                           # v1.4.0, B6
        for r in self.R.A.get("left_out") or []:
            sel = f"arrays.left_out[area={r['area']};period={r['period']}]"
            i = r["index"]
            x_ = self.spec["exclude_area_periods"][i]
            if r["area_name"] in whole and not one:
                if r["area_name"] in done:
                    continue
                done.add(r["area_name"])
                when = f", every {self.spec['period'].get('label', 'period')}, as a whole"
            else:
                when = "" if one else f" {k(sel + '.period', 'period')}"
            out.append(f"Left out on the decision of the user: {k(sel + '.area_name', 't')}" + when
                       + f". Reason: {k(f'spec.exclude_area_periods.{i}.reason', 't')}{stop(x_['reason'])} Source: "
                       f"{k(f'spec.exclude_area_periods.{i}.source', 't')}{stop(x_['source'])}")
        return out

    def rules_text(self):
        """F23 (v1.4.0, J5): each default rule of the request that the analysis chat applied (rules_applied), with its
        case, quoted from the specification (C29)."""
        parts = []
        for i, x in enumerate(self.spec.get("rules_applied") or []):
            what = {"no_stratum_reaches_minn": f"the minimum stratum size of the engine was set to minn = "
                                               f"{k('meta.settings.minn', 'n')}",
                    "outside_grid": f"the {self.U} outside the stratum grid were declared with the meaning and the source "
                                    f"that the request gives"}[x["rule"]]
            parts.append(f"{check_report.RULE_SENTENCE}, {what}. The case: {k(f'spec.rules_applied.{i}.case', 't')}"
                         f"{stop(x['case'])}")
        return " ".join(parts)

    def breaks_text(self):
        """F19 (Q3): the known breaks in the reporting of the source."""
        parts = []
        for b in self.R.A.get("breaks") or []:
            i = b["index"]
            if b["areas"] == "all":
                where = f"every {self.A}"
            else:
                nm = list(b["areas"])
                where = nm[0] if len(nm) == 1 else ", ".join(nm[:-1]) + " and " + nm[-1]
            b_ = self.spec["source"]["breaks"][i]
            parts.append(f"From {k(f'arrays.breaks[index={i}].period', 'period')}, in {where}: "
                         f"{k(f'spec.source.breaks.{i}.event', 't')}{stop(b_['event'])} Source: "
                         f"{k(f'spec.source.breaks.{i}.source', 't')}{stop(b_['source'])}")
        if not parts:
            return ""
        return ("Known breaks in the reporting of the source, from the specification. " + " ".join(parts)
                + " The breaks are reported, not acted on.")

    # ---- data and strata -------------------------------------------------------------------------------------------
    def data(self):
        sec = "Data and strata"
        A, Ap, U, P, Pp = self.A, self.Ap, self.U, self.P, self.Pp
        self.add("h2", sec, sec)
        one = len(self.spec["period"]["periods"]) == 1                                              # F10
        pooled = "" if one else f"The {Pp} are pooled, so that each stratum combines the {U} of all {Pp} of the analysis. "
        tabs = (f"Table A the {U} by {A} and {P}" if one else                                            # F18, A1
                f"Table A the {U} by {A} and {P} and Table B the national series by {P}")
        self.add("p", sec, f"The strata are the combinations of {self.adim}. {pooled}Table 1 describes the analytical sample, Figure 1 the flow into "
                           f"it, {tabs}. The data report of the package gives every check of the build.")
        bt = self.breaks_text()                                                                     # F19, Q3
        if bt:
            self.add("p", sec, bt)
        lo = self.left_out_items()                                                                  # F19, Q4
        if lo:
            self.add("p", sec, " ".join(lo) + f" The analysis treats {'it' if len(lo) == 1 else 'them'} as not reported.")
        rt = self.rules_text()                                                                      # F23, J5
        if rt:
            self.add("p", sec, rt)
        for o in self.outs:
            al = o["alias"]
            b = f"{al}.build."
            t = (f"**{self.lab(al)}.** The analytical sample holds {self.c(al + '.N', self.Usg, U)} and counts "   # F11, F14
                 f"{self.c(al + '.cases', self.cw(al, 'singular'), self.cw(al))} ({k(al + '.prevalence', '1%')}) in "
                 f"{self.c(al + '.K_all', 'occupied stratum', 'occupied strata')} of the "
                 f"{self.c(b + 'table_rows', 'cell', 'cells')} of the {A} by stratum grid ({self.c(al + '.d.n_areas', A, Ap)} by "
                 f"{self.c(al + '.d.n_sd', 'sociodemographic stratum', 'sociodemographic strata')}), "
                 + (f"from a single {P}. " if one else f"{self.c(b + 'n_periods_in_analysis', P, Pp)} pooled. "))
            if self.has(b + "checksum_pass"):
                t += ("The checksums of the specification hold. " if self.v(b + "checksum_pass") else
                      "The checksums of the specification do not hold. ")
            if specmod.single_period(self.spec):                                        # F13, V9 rule a
                pass
            elif self.v(b + "area_periods_nonreported"):
                t += (f"Of the {self.c(b + 'area_periods', self.AP, self.APp)}, {k(b + 'area_periods_nonreported', 'n')} "
                      f"{self.pl(b + 'area_periods_nonreported', 'was', 'were')} not reported by the {A} "
                      f"({k(b + 'nonreported_list', 'aplist')}). ")
            else:                                                                                       # F10
                t += (f"All {self.c(b + 'area_periods', self.AP, self.APp)} were reported. " if self.v(b + 'area_periods') != 1
                      else f"The {self.c(b + 'area_periods', self.AP, self.APp)} was reported. ")
            if self.v(b + "masked_n") > 0:
                t += (f"The publisher masked {self.c(b + 'stratum_periods_masked', self.SP, self.SPp)} in "      # F14
                      f"{self.c(b + 'area_periods_masking', self.AP, self.APp)}, {self.c(b + 'masked_n', self.Usg, U)} "
                      f"({k(b + 'masked_share', '2%')} of the published total of "
                      f"{k(b + 'published_national_total', 'n')}), derived from the published margins of the {A}. "
                      f"{self.pl(b + 'masked_n', 'It is', 'They are')} left "
                      f"out of the main analysis (complete case)")
                mr = self.masking_run(al)                                                           # F17, A2
                if not mr:
                    t += ", and no sensitivity analysis of the masked cells was run. "
                elif set(mr) <= {"H2", "H3", "H4"}:
                    t += " and allocated in the sensitivity analyses. "
                elif set(mr) <= {"H5", "H6"}:
                    t += " and dropped in the sensitivity analyses. "
                else:
                    t += " and allocated or dropped in the sensitivity analyses. "
            else:
                t += "No cell was masked. "
            og = self.has(b + "outside_grid_n")                                                    # F16
            if og:
                i_ = self.oi(al)
                nk = b + "outside_grid_n"
                og_ = self.outs[i_]["outside_grid"]
                t += (f"The published totals also count {self.c(nk, self.Usg, U)} "
                      f"({k(b + 'outside_grid_share', '2%')} of the published total of {k(b + 'published_national_total', 'n')}) "
                      f"and {self.c(b + 'outside_grid_cases', self.cw(al, 'singular'), self.cw(al))} "
                      f"that belong to no stratum, in {self.c(b + 'outside_grid_area_periods', self.AP, self.APp)} "
                      f"({k(b + 'outside_grid_list', 'aplist')}). {self.pl(nk, 'It is', 'They are')} not analysed. The "
                      f"specification describes {self.pl(nk, 'it', 'them')} as follows: "
                      f"{k(f'spec.outcomes.{i_}.outside_grid.meaning', 't')}{stop(og_['meaning'])} Source: "
                      f"{k(f'spec.outcomes.{i_}.outside_grid.source', 't')}{stop(og_['source'])} ")
            built = self.built()                                                                    # v1.4.0, B3
            if self.has(b + "left_out_n"):                                                         # F19, Q4
                nk = b + "left_out_n"
                t += (f"The {self.c(b + 'left_out_area_periods', self.AP, self.APp)} left out "
                      f"({k(b + 'left_out_list', 'aplist')}) held {self.c(nk, self.Usg, U)} "
                      f"({k(b + 'left_out_share', '2%')} of the {'published total' if not built else 'total'}) and "
                      f"{self.c(b + 'left_out_cases', self.cw(al, 'singular'), self.cw(al))} by the "
                      f"{'published ' if not built else ''}{A} {self.pl(b + 'left_out_area_periods', 'total', 'totals')}"
                      f"{'' if not built else ' built from the ' + built}, which are not analysed. ")
            if built:                                                                               # v1.4.0, B3
                t += (f"The source publishes no totals: the hub builds the totals and margins as sums of the "
                      f"{'strata' if built == 'strata' else 'records'}, so that their reconciliation with the analysed "
                      f"{U} and their additivity test nothing. ")
            else:
                t += (f"The strata added up to the published margin in {k(b + 'additivity_pass', 'n')} of the "      # F11, F14
                      f"{self.c(b + 'additivity_checked', self.AP, self.APp)} where every cell was visible"
                      + (f", and the margin of the other {self.c(b + 'additivity_outside_grid', self.AP, self.APp)} also "
                         f"counts the {U} outside the stratum grid. " if og and self.v(b + "additivity_outside_grid") else ". "))
            if self.v(b + "empty_strata"):
                t += (f"{k(b + 'empty_strata', 'n')} {self.pl(b + 'empty_strata', 'stratum holds', 'strata hold')} no {U} once the "
                      f"masked cells are left out. ")
            d = f"{al}.d."
            if self.v(d + "n_below_minn"):                                                              # F7
                t += (f"{k(d + 'n_below_minn', 'n')} of the {self.c(al + '.K_all', 'stratum', 'strata')} {self.pl(d + 'n_below_minn', 'holds', 'hold')} "
                      f"fewer {U} than the minimum size of the engine, minn = {k('meta.settings.minn', 'n')} "
                      f"({self.c(d + 'N_below_minn', self.Usg, U)}). As in the engine, {self.pl(d + 'n_below_minn', 'it is', 'they are')} left out of "
                      f"the measures that give every stratum the same weight: the size-standardised variance partition (VPC*), "
                      f"the coAUC* and the coAUC*EAR, the EAR of the {Ap} and the {A} ARD*, the shared stratum ARD components "
                      f"and the stratum ARD modification components, and the CCI, G and CMI. {self.pl(d + 'n_below_minn', 'It enters', 'They enter')}, "
                      f"with {self.pl(d + 'n_below_minn', 'its', 'their')} own share and Wilson interval, every measure that counts {U}: the crude shares "
                      f"of the {Ap} and of the sociodemographic strata, the crude VPC, the coAUC and the classification of "
                      f"Question 6. ")
            else:
                t += f"No stratum is below the minimum size of the engine, minn = {k('meta.settings.minn', 'n')}. "
            if self.v(d + "n_small"):
                t += (f"{k(d + 'n_small', 'n')} of the {self.c(al + '.K_all', 'stratum', 'strata')} {self.pl(d + 'n_small', 'holds', 'hold')} fewer than "
                      f"{self.spec['settings']['small_stratum']} {U} (settings.small_stratum). {self.pl(d + 'n_small', 'It is', 'They are')} not "
                      f"drawn in Figure 3a or in the strip plots of the report sheet, and {self.pl(d + 'n_small', 'it is', 'they are')} left out of "
                      f"the range of stratum shares of Question 1 and of the most evident modification components of "
                      f"Question 2. ")
            else:                                                                                       # F7
                t += f"No stratum holds fewer than {self.spec['settings']['small_stratum']} {U} (settings.small_stratum). "
            if self.has(b + "smallest_area"):
                t += (f"The smallest stratum, {k(b + 'smallest_sd', 'stratum')} in {k(b + 'smallest_area', 't')}, held "
                      f"{self.c(b + 'smallest_n', self.Usg, U)}. ")
            bm = o.get("benchmark")
            if bm:                                                                                      # F8
                t += (f"The benchmark is a share of {self.cw(al)} of at most {k(al + '.bm.value', '1%')}, met at or below it. "
                      f"Source of the benchmark: {k(al + '.bm.source', 't')}{stop(bm['source'])} ")         # v1.6.0, 1.3
                if bm.get("published") is not None:
                    t += (f"It was stated for the published direction as {k(al + '.bm.published', '1%')} and is converted to "
                          f"the analysed case as 100% minus that value. ")
            self.add("p", sec, t.strip())
            if specmod.single_period(self.spec):                                        # F13, V9 rule a
                continue
            flags = self.R.A.get("flags", {}).get(al) or []
            ft = (f"The anomaly rule of the data report compares the share of each {self.AP} in the national total of the "
                  f"{P} with the median share of the {A}. It flags {k(b + 'anomaly_flags', 'n')} "
                  f"{self.pl(b + 'anomaly_flags', self.AP, self.APp)}")
            if flags:
                parts = []
                for f_ in flags:
                    s_ = f"arrays.flags.{al}[area={f_['area']};period={f_['period']}]"
                    parts.append(f"{k(s_ + '.area_name', 't')} {k(s_ + '.period', 'period')} ({'low' if f_['direction'] == 'low' else 'high'}, "
                                 f"{k(s_ + '.ratio', '2')} times the median share)")
                ft += ": " + (", ".join(parts[:-1]) + " and " + parts[-1] if len(parts) > 1 else parts[0])
            ft += ". The flags are reported, not acted on (Table B)."
            ft += " " + self.share_rule_text(b)                                               # v1.4.0, Q1
            self.add("p", sec, ft)

    # ---- methods -----------------------------------------------------------------------------------------------------
    def methods(self):
        sec = "Methods"
        A, Ap, U, P, Pp = self.A, self.Ap, self.U, self.P, self.Pp
        f = self.B.f
        small = self.spec["settings"]["small_stratum"]
        self.add("h2", sec, sec)
        self.add("p", sec,
                 f"The analysis applies Simple-Means MAIHDA (S-MAIHDA) as the S-MAIHDA preprint defines it, version 2, and reads "
                 f"the measures by the questions of the ESS preprint, version 2, Sections 2.3.1 and 2.3.2, with their formulas "
                 f"in S2 Text of the ESS preprint (SI-B). The {A} is the context, and the strata are the combinations of "
                 f"{self.adim}, kept intact. Every measure is computed from the observed shares of the {specmod.asd_words(self.spec)} "
                 f"(A-SD) strata, and no model is fitted for the main results. The engine is smaihda {k('meta.engine.version', 't')} "
                 f"in Python. Its R version recomputes every point estimate as an independent check."
                 + ("" if specmod.unit_is_person(self.spec) else                                        # v1.4.0, W2
                    f" The counts are of {U}, not of persons: a person can be counted more than once, so that the "
                    f"measures describe {U}."))
        self.add("p", sec,
                 f"Specific contextual effects (Table 2). The reference, p*, is the plain mean of the stratum shares. The {A} EAR, "
                 f"p*<sub>{A}</sub>, is the share of the {A} standardised for composition, the plain mean of its stratum shares, and "
                 f"the {A} ARD* is its difference from p*. The stratum ARD, Δ<sub>stratum</sub>, is the difference of a stratum "
                 f"from the EAR of its {A}. Its mean over the {Ap} is the shared stratum ARD component, δ<sub>SD</sub>, and the "
                 f"rest is the stratum ARD modification component, γ<sub>stratum</sub>. Each observed share is the exact sum "
                 f"{f(f'p<sub>stratum</sub> = p* + {A} ARD* + δ<sub>SD</sub> + γ<sub>stratum</sub>')}. A modification component "
                 f"beyond 1.96 standard errors, computed with {f('(cases + 1)/(n + 2)')}, is counted against the count expected by "
                 f"chance, 5% of the strata.")
        self.add("p", sec,
                 f"General contextual effect (Table 4). The standardised variance partition coefficients, VPC*, of the {A} and of "
                 f"the A-SD strata are computed as if all strata had the same size and corrected for binomial noise. The inequality "
                 f"between the strata splits into the CCI, the part between {Ap}, G, the additive shared gradient, and the CMI, "
                 f"the part carried by the stratum ARD modification components. The coAUC* is the contextual area under the ROC curve "
                 f"with every context of the same size, for the "
                 f"A-SD strata and for the {A}, and the coAUC*EAR represents each {A} by its EAR, so that it is standardised for "
                 f"size and composition.")
        self.add("p", sec,
                 f"Discriminatory accuracy. The coAUC counts every {self.Usg} once, with the strata at their "
                 f"observed sizes. At the threshold of the crude overall share, the strata at or above it are classified as high "
                 f"risk, and the sensitivity, specificity, positive predictive value, false negatives and false positives follow. "
                 f"The coAUC* and the coAUC are rated with the bands of Table 5 (Table 1 of the S-MAIHDA preprint, after Merlo, "
                 f"Wagner and Leckie), an approximate guide.")
        self.add("p", sec,
                 f"Uncertainty (ESS preprint, Section 2.4, and S2 Text, B.6). The {Ap} and the strata are the observed set, not a "
                 f"sample of exchangeable contexts. The 95% confidence intervals come from the within-context bootstrap: the "
                 f"{Ap} and the strata are held fixed and the {U} are resampled within each cell, B = {k('meta.settings.B', 'n')} "
                 f"{'replicate' if self.spec['settings']['B'] == 1 else 'replicates'} with seed {k('meta.settings.seed', 't')}, and the percentile intervals are recentred on the "
                 f"estimate and truncated. The minimum stratum size of the engine is minn = {k('meta.settings.minn', 'n')}: "
                 f"a measure that gives every stratum the same weight uses the strata with at least minn {U}, and a measure "
                 f"that counts {U} uses every stratum (smaihda, note of version 1.6.2). "                       # F7
                 + (small_sentence(self.spec, [f[0] for f in self.figures]) + " " if self.figures else "")
                 + f"{'They' if self.figures else f'Strata with fewer than {small} {U}'} are also left out of the selection "
                   f"of the most evident modification components of Question 2."
                 + (" " + minn_sentence(self.spec, [f[0] for f in self.figures])
                    if self.figures and any(self.v(o["alias"] + ".d.n_below_minn") for o in self.outs) else ""))
        # F17 (v1.3.0, D1): decided per outcome from the locked rows of the sensitivity analyses
        mt = list((self.spec.get("masking") or {}).get("sensitivity") or [])
        ex = [x["tag"] for x in self.spec.get("sensitivity_extra") or []]
        ran = {t_ for o in self.outs for t_ in self.sens_tags(o["alias"])}
        lst = [t_ for t_ in mt + ex if t_ in ran]                    # the versions of Table SI-3, in the order of the spec
        masked = [o for o in self.outs if self.v(o["alias"] + ".build.masked_n") > 0]
        clear = [o for o in self.outs if o not in masked]
        if masked:
            t = f"Masked cells. The main analysis is complete case: the masked {self.SPp} are left out. "
            if lst:
                t += f"The sensitivity analyses ({', '.join(lst)}) are described with Table SI-3. "
            if clear and mt:
                t += (f"{'The outcome' if len(clear) == 1 else 'The outcomes'} {self.outlist(clear)} "
                      f"{'has' if len(clear) == 1 else 'have'} no masked cell, so the handlings of the masked cells were not "
                      f"run for {'it' if len(clear) == 1 else 'them'}. ")
        else:
            t = (f"Masked cells. No cell was masked, so the main analysis leaves no {self.SP} out"
                 + (f", and the sensitivity analyses of the masked cells ({', '.join(mt)}) were not run. " if mt else ". "))
            if lst:
                t += f"The sensitivity analyses ({', '.join(lst)}) are described with Table SI-3. "
        self.add("p", sec, t.strip())

    # ---- results by question -------------------------------------------------------------------------------------------
    def most_evident(self, al):
        """The most evident modifications (rule D5 of hub/derived.py), grouped by stratum, ties merged as in the ESS text."""
        tm = self.R.A["top_modifications"][al]
        out, by_sd = [], []
        for t_ in tm:
            if not by_sd or by_sd[-1][0] != t_["sd"]:
                by_sd.append((t_["sd"], []))
            by_sd[-1][1].append(t_)
        twin_key = f"{al}.d.gamma_msq_twin_sd"
        for sd, rows in by_sd:
            skey = f"{al}.d.gamma_msq_top_sd" if sd == self.v(f"{al}.d.gamma_msq_top_sd") else twin_key
            groups = []
            for t_ in rows:
                sel = f"arrays.top_modifications.{al}[cntry={t_['cntry']};sd={t_['sd']}]"
                written = self.R.render(sel + ".gamma", "+1")[0]
                if groups and groups[-1][0] == written:
                    groups[-1][1].append(sel)
                else:
                    groups.append((written, [sel]))
            parts = []
            for _, sels in groups:
                names = [k(s + ".area_name", "t") for s in sels]
                nm = " and ".join(names) if len(names) <= 2 else ", ".join(names[:-1]) + " and " + names[-1]
                parts.append(f"{nm} ({k(sels[0] + '.gamma', '+1')} points{' in each' if len(sels) > 1 else ''})")
            areas = ", ".join(parts[:-1]) + " and " + parts[-1] if len(parts) > 1 else parts[0]
            out.append(f"in the stratum ({k(skey, 'stratum')}) in {areas}")                                         # F11
        return out

    def results(self):
        sec0 = "Results"
        A, Ap, U = self.A, self.Ap, self.U
        self.add("h2", sec0, "Results by question")
        self.add("p", sec0, f"The answers follow Section 3 of the ESS preprint, for each outcome. Table 6 gives every measure with its "
                            f"95% confidence interval.")
        Q = [("Question 1", f"How much do the averages differ between {Ap} and between strata?", self.q1),
             ("Question 2", f"Do the {Ap} only shift {self.q2_level()}, or do they also change the sociodemographic differences?", self.q2),
             ("Question 3", f"How much of the individual heterogeneity is structured by the {A} and the A-SD strata?", self.q3),
             ("Question 4", "Where does the inequality between the strata lie?", self.q4),
             ("Question 5", f"How well are {U} classified by the {A} and the A-SD strata?", self.q5),
             ("Question 6", "What would be reached, and what would be left out, by a strategy directed at the high-risk strata?", self.q6)]
        for qid, qtext, fn in Q:
            self.add("h3", qid, f"{qid}. {qtext}")
            for o in self.outs:
                self.add("p", qid, f"**{self.lab(o['alias'])}.** " + fn(o["alias"]))

    def q1(self, p):
        A, Ap = self.A, self.Ap
        d = p + ".d."
        t = (f"The crude share of {self.cw(p)} was {k(p + '.prevalence', '1%')} and ranged from {k(d + 'crude_min', '1%')} in "
             f"{k(d + 'crude_min_area', 't')} to {k(d + 'crude_max', '1%')} in {k(d + 'crude_max_area', 't')} (Table 1, Figure 3a, "
             f"top band). Standardisation for composition raised the level of {k(d + 'n_raised', 'n')} "
             f"{self.pl(d + 'n_raised', A, Ap)} and lowered that of "
             f"{k(d + 'n_lowered', 'n')}. The {A} EAR ranged from {k(d + 'ear_min', '1%')} in {k(d + 'ear_min_area', 't')} to "
             f"{k(d + 'ear_max', '1%')} in {k(d + 'ear_max_area', 't')}. Pooled across {Ap}, the sociodemographic strata ranged "
             f"from {k(d + 'sd_pooled_min', '1%')} ({k(d + 'sd_pooled_min_sd', 'stratum')}) to {k(d + 'sd_pooled_max', '1%')} "
             f"({k(d + 'sd_pooled_max_sd', 'stratum')}). Among the A-SD strata with at least {self.spec['settings']['small_stratum']} "
             f"{self.U}, the share ranged from {k(d + 'cell_large_min', '1%')} ({k(d + 'cell_large_min_sd', 'stratum')} in "
             f"{k(d + 'cell_large_min_area', 't')}) to {k(d + 'cell_large_max', '1%')} ({k(d + 'cell_large_max_sd', 'stratum')} "
             f"in {k(d + 'cell_large_max_area', 't')}). Free of composition, the shared stratum ARD components ranged from "
             f"{k(d + 'delta_min', '+1')} points ({k(d + 'delta_min_sd', 'stratum')}) to {k(d + 'delta_max', '+1')} points "
             f"({k(d + 'delta_max_sd', 'stratum')}), and the {A} ARD* from {k(d + 'ard_min', '+1')} points in "
             f"{k(d + 'ear_min_area', 't')} to {k(d + 'ard_max', '+1')} points in {k(d + 'ear_max_area', 't')}, around the "
             f"reference p* of {k(p + '.pstar', '1%')} (Table 6). ")
        span_sd = self.v(d + "delta_max") - self.v(d + "delta_min")          # comparison of stored ranges, not reported
        span_a = self.v(d + "ard_max") - self.v(d + "ard_min")
        if span_sd > span_a:
            t += f"Free of composition, the sociodemographic strata differed more than the {Ap}."
        elif span_sd < span_a:
            t += f"Free of composition, the {Ap} differed more than the sociodemographic strata."
        else:
            t += f"Free of composition, the {Ap} and the sociodemographic strata spanned the same range."
        if self.has(p + ".bm.value"):                                                                    # F8
            b = p + ".bm."
            if self.v(b + "met") and round(self.v(b + "diff_abs"), 1) == 0:
                t += f" The overall share lay at the benchmark of {k(b + 'value', '1%')}, which meets it."
            elif self.v(b + "met"):
                t += f" The overall share met the benchmark of {k(b + 'value', '1%')}: it lay {k(b + 'diff_abs', '1')} points below it."
            else:
                t += f" The overall share did not meet the benchmark of {k(b + 'value', '1%')}: it lay {k(b + 'diff_abs', '1')} points above it."
            ac, ae, sm = b + "areas_crude_met", b + "areas_ear_met", b + "strata_met"                       # F14, F27
            t += (f" Of the {self.c(d + 'n_areas', self.A, Ap)}, {self.none_or(ac)} met it by {self.its(ac)} crude share "
                  f"and {self.none_or(ae)} by {self.its(ae)} EAR, and {self.none_or(sm)} of the "
                  f"{self.c(p + '.K_all', 'A-SD stratum', 'A-SD strata')} by {self.its(sm)} share.")
        return t

    def q2(self, p):
        A, Ap = self.A, self.Ap
        d = p + ".d."
        fig3c = " (Figure 3c)" if self.drawn("fig3c") else ""                                     # F18, D2
        t = (f"The stratum ARD modification components{fig3c} summarise whether the {Ap} change the sociodemographic "
             f"differences. Of the {self.c(d + 'K_std', 'component', 'components')}, {k(d + 'gamma_sig', 'n')} lay more than 1.96 standard errors "
             f"from zero, against about {k(d + 'gamma_sig_chance', '0')} expected by chance if no {A} modified anything (Table 6). ")
        t += ("The count lies above the count expected by chance, so the {Ap} changed the sociodemographic differences as "
              "well as their level. " if self.v(d + "gamma_sig") > self.v(d + "gamma_sig_chance") else
              "The count does not exceed the count expected by chance. ").replace("{Ap}", Ap)
        if self.v(d + "floor_cells"):
            t += (f"In {k(d + 'floor_cells', 'n')} {self.pl(d + 'floor_cells', 'stratum', 'strata')} the expected share is negative, so the modification component is partly "
                  f"the floor of the scale. {self.pl(d + 'floor_cells', 'It carries', 'They carry')} {k(d + 'floor_share_Vcmi', '1')}% of the variance of the modification "
                  f"components{' (Table 3)' if self.has_table3() else ''}. ")                       # F18, D2
        else:
            t += "No expected share is negative, so the floor of the scale does not enter the modification components. "
        dim, src = specmod.twin_dimension(self.spec)
        top = f"{k(d + 'gamma_msq_top_sd', 'stratum')}"
        if self.has(d + "gamma_msq_twin_sd"):
            dl = next(x["label"] for x in self.spec["sociodemographic"] if x["name"] == dim)
            t += (f"The mean squared modification component was largest in the stratum ({top}). Its pair, which differs "
                  f"from it only in {dl}, is the stratum ({k(d + 'gamma_msq_twin_sd', 'stratum')}). ")      # F5, F11
        else:
            t += (f"The mean squared modification component was largest in the stratum ({top}). No second stratum is paired "
                  f"with it, since "
                  f"the first sociodemographic dimension is not binary and the spec names no other dimension for the "
                  f"pair. ")                                                              # F5 (F9: no number word)
        parts = self.most_evident(p)
        if parts:
            t += ("The most evident modification components, large and precisely estimated, were " +
                  (", and ".join(parts) if len(parts) > 1 else parts[0]) + ".")
        return t.strip()

    def q3(self, p):
        A, Ap, U = self.A, self.Ap, self.U
        t = (f"The VPC* was {k(p + '.VPC_ASD_c', '1%')} for the A-SD strata and {k(p + '.VPC_A_c', '1%')} for the {A} alone "
             f"(Table 6). Read as proposed by Tjur, the {self.cw(p)} were in strata whose share was on average "          # F11
             f"{k(p + '.VPC_ASD_c', '1')} points higher than that of the strata of the non-cases, the reading of the "
             f"corrected VPC* where all strata have the same size and there is no binomial noise. By the categorisation of "
             f"Table 5, the coAUC* rated the general contextual effect as {k(p + '.band.AUC_s', 't')} for the A-SD strata, "
             f"with a coAUC* of {k(p + '.AUC_s', 'CI1%')}. For the {A}, the coAUC* was {k(p + '.AUC_area_s', '1%')} ({k(p + '.band.AUC_area_s', 't')}) "
             f"and the coAUC*EAR {k(p + '.coAUC_EAR', '1%')} ({k(p + '.band.coAUC_EAR', 't')}). ")
        dlt = self.v(p + ".AUC_area_s_minus_EAR")
        if dlt > 0:
            t += (f"Standardising the composition of the {Ap} lowered their coAUC*, so part of the general contextual effect of "
                  f"the {A} came from the sociodemographic composition of its population.")
        elif dlt < 0:
            t += f"Standardising the composition of the {Ap} raised their coAUC*."
        else:
            t += f"Standardising the composition of the {Ap} left their coAUC* unchanged."
        return t

    def q4(self, p):
        A, Ap = self.A, self.Ap
        names = {"CCI": f"between {Ap}", "G": "in the additive shared gradient", "CMI": "in the stratum ARD modification components"}
        vals = {x: self.v(f"{p}.{x}") for x in names}
        top = max(vals, key=vals.get)                                       # comparison of stored values
        return (f"The CCI was {k(p + '.CCI', '1%')}, the part of the inequality between the strata that lies between {Ap}. "
                f"The additive shared gradient, G, was {k(p + '.G', '1%')}, the part that the shared stratum ARD components repeat "
                f"in every {A}. The CMI was {k(p + '.CMI', '1%')}, the part that the stratum ARD modification components carry (Table 6). The "
                f"largest part of the inequality between the strata lay {names[top]}.")

    def q5(self, p):
        A, U = self.A, self.U
        return (f"The A-SD strata separated the {self.cw(p)} from the non-cases with a coAUC of {k(p + '.AUC', '1%')}, rated "   # F11
                f"{k(p + '.band.AUC', 't')} by the categorisation of Table 5, and the {A} alone with a coAUC of "
                f"{k(p + '.AUC_area', '1%')}, rated {k(p + '.band.AUC_area', 't')} (Table 6). The difference between them, the "
                f"discriminatory information that the sociodemographic dimensions add to the {A}, was "
                f"{k(p + '.AUC_added_by_SD', '+1')} points.")

    def q6(self, p):
        U, cw = self.U, self.cw(p)
        d = p + ".d."
        return (f"At the overall share of {k(p + '.prevalence', '1%')}, {k(d + 'flag_n', 'n')} of the "          # F14
                f"{self.c(p + '.K_all', 'stratum', 'strata')} {self.pl(d + 'flag_n', 'was', 'were')} classified as high risk. "
                f"{self.pl(d + 'flag_n', 'It', 'They')} held {k(d + 'flag_share_individuals', '1%')} of the {U} and "
                f"{k(d + 'flag_share_cases', '1%')} of the {cw}, a sensitivity of {k(p + '.sens', '1%')}, with a specificity of "
                f"{k(p + '.spec', '1%')} and a positive predictive value of {k(p + '.ppv', '1%')}. Of the {cw}, "            # F11
                f"{k(d + 'FN_share', '1%')} were in strata classified as low risk (false negatives, {k(d + 'FN', 'n')} of "
                f"{k(p + '.cases', 'n')}). Of the non-cases, {k(d + 'FP_share', '1%')} were in strata classified as high "
                f"risk (false positives, {k(d + 'FP', 'n')} of {k(d + 'noncases', 'n')}).")

    # ---- sensitivity analyses --------------------------------------------------------------------------------------------
    def sensitivity(self):
        sec = "Sensitivity analyses"
        self.add("h2", sec, sec)
        rows = self.R.A.get("sensitivity") or []
        sp = self.spec
        defines = bool((sp.get("masking") or {}).get("sensitivity") or sp.get("sensitivity_extra") or sp.get("weights"))
        if not defines and not any(r["tag"] != "H1" for r in rows):                                 # F17, D1
            self.add("p", sec, "The specification defines no sensitivity analysis.")
            return
        one = specmod.single_period(sp)
        for o in self.outs:
            al = o["alias"]
            if not self.has(f"{al}.sens.max_change"):
                if self.v(al + ".build.masked_n") > 0:                                              # F17
                    self.add("p", sec, f"**{self.lab(al)}.** No version of the sensitivity analyses applies to this outcome: "
                                       f"the specification names no handling of its masked cells and no other version.")
                else:
                    self.add("p", sec, f"**{self.lab(al)}.** No version of the sensitivity analyses applies to this outcome, "
                                       f"since it has no masked cells and no other version names it.")
                continue
            meas = SENS_NAMES.get(self.v(f"{al}.sens.max_change_measure"), "a measure").replace("{A}", self.A)
            t = (f"**{self.lab(al)}.** Over the versions of Table SI-3, the largest change of a measure of Table 6 from the main "
                 f"analysis was {k(al + '.sens.max_change', '1')} points, in {meas} under {k(al + '.sens.max_change_version', 't')}.")
            tags = [r["tag"] for r in rows if r["outcome"] == al and r["tag"] != "H1"]
            same56 = one and "H5" in tags and "H6" in tags                                          # F17, B5
            per = []
            for tg in tags:
                if same56 and tg == "H6":
                    continue
                if self.has(f"{al}.sens.{tg}.max_change"):
                    mm = SENS_NAMES.get(self.v(f"{al}.sens.{tg}.max_change_measure"), "a measure").replace("{A}", self.A)
                    nm = "H5 and H6" if same56 and tg == "H5" else tg
                    per.append(f"{nm} {k(f'{al}.sens.{tg}.max_change', '1')} points ({mm})")              # F5
            if per:
                t += " By version, the largest change was " + (", ".join(per[:-1]) + " and " + per[-1] if len(per) > 1 else per[0]) + "."
            if same56:
                t += (f" With a single {self.P}, H5 and H6 leave out the same {self.Ap}, so that they are the same analysis "
                      f"(Table SI-3).")
            self.add("p", sec, t)

    # ---- checks -------------------------------------------------------------------------------------------------------
    def checks(self):
        sec = "Checks"
        P = self.P
        self.add("h2", sec, sec)
        items = []
        if self.has("build.period_count_test_pass"):
            # F15 (v1.1.0, item 4): the count of the analysis is that of its periods (<o>.build.n_periods_in_analysis of the
            # first outcome, equal to the periods of the spec when the test passes), and the periods of the source follow
            # it where the source holds more ("(1 of the 4 quarters of the source)"); F12: a count of one takes the singular
            nk = f"{self.outs[0]['alias']}.build.n_periods_in_analysis"
            n, ns = self.v(nk), self.v("periods.n")
            src = "" if n == ns else f" of the {k('periods.n', 'n')} {self.pl('periods.n', self.P, self.Pp)} of the source"
            head = (f"The {self.P} of the analysis is that" if n == 1 else f"The {self.Pp} of the analysis are those")
            items.append(f"{head} of the specification ({k(nk, 'n')}{src if src else ' ' + self.pl(nk, self.P, self.Pp)}): "
                         + ("passed." if self.v("build.period_count_test_pass") else "failed."))
        for o in self.outs:
            al = o["alias"]
            if self.has(f"{al}.build.checksum_pass"):
                items.append(f"{self.lab(al)}: the checksums of the specification (strata, {self.U}, cases and share) "
                             + ("hold." if self.v(f"{al}.build.checksum_pass") else "do not hold."))
            items.append(f"{self.lab(al)}: CCI, G and CMI sum to {k(al + '.decomp_sum', '1')}%, and the coAUC*EAR of the engine "
                         f"equals that of the independent program SI-2b ({k(al + '.coAUC_EAR', '4')} and "
                         f"{k(al + '.coAUC_EAR_SI2b', '4')}).")
        if self.has("R.all_agree_8dp"):
            items.append("Python and R: every point estimate agrees to 8 decimals" + ("." if self.v("R.all_agree_8dp") else ": no, the run stops.")
                         + f" Interval limits differ by at most {self.dmax('R.max_interval_limit_diff')} points, since the engines "
                           f"draw different random streams.")
        if self.has("re.auc_diff_max"):
            items.append(f"Random-effects MAIHDA (S4 Text, Table S1, Figure S9): the coAUC of the strata differs from the simple "
                         f"means by at most {self.dmax('re.auc_diff_max')} points, and the sensitivity, specificity and positive "
                         f"predictive value by at most {self.dmax('re.cls_diff_max')} points.")
        if self.R.A.get("bootstrap"):
            items.append(f"Intervals (Table SI-5): the within-context intervals against the raw percentile intervals and the "
                         f"cluster bootstrap by {self.A}.")
        items.append("The figures draw only stored values: every value drawn and every number printed is checked against the "
                     "locked file (hub/check_report.py --figures).")
        for it in items:
            self.add("li", sec, it)

    # ---- tables and figures ------------------------------------------------------------------------------------------
    def captions(self):
        A, Ap, U = self.A, self.Ap, self.U
        small = self.spec["settings"]["small_stratum"]
        g = self.spec["area"].get("group")
        grp = (f" Blue, {k('spec.area.group.label', 't')}{stop(g['label'])} Orange, other {Ap}." if g else "")
        src = f" Source: {k('spec.source.dataset', 't')}, {specmod.source_verb(self.spec)} {k('build.extract_date', 'date')}."
        minn = self.spec["settings"]["minn"]
        hatch = lambda al, what: (f" Hatched: strata with fewer than {minn} {self.Usg if minn == 1 else U}, which have no {what} (minn)."
                                  if self.v(al + ".d.n_below_minn") else "")                                         # F7
        cap = {}
        cap["fig1"] = lambda al: f"Figure 1. Flow into the analytical sample. The counts are those of the locked file.{src}"
        cap["fig2"] = lambda al: (
            f"Figure 2, {self.lab(al)}. First example. How an observed share splits into absolute risk "
            f"differences. The same sociodemographic position, {k(al + '.d.delta_max_sd', 'stratum')}, the stratum with the "
            f"largest shared stratum ARD component, in the example {Ap}. Each observed share (white bar) is the exact sum of the "
            f"terms to its left: the reference, p*, the {A} ARD*, the shared stratum ARD component and the stratum ARD "
            f"modification component. Across all strata, the variances of the differences give the CCI, G and CMI "
            f"(Table 4). Differences in percentage points. No model is fitted.{src}")
        cap["fig3a"] = lambda al: (
            f"Figure 3a, {self.lab(al)}. Questions 1 and 2. The share of {self.cw(al)} in the {Ap} and in the A-SD strata. Top "
            f"band: a row for each {A}, ordered by crude share. Filled dot, crude share with its Wilson 95% confidence interval. "
            f"Open dot, EAR. The segment between them is the composition gap. Lower bands: a dot for each {A} within a "
            f"sociodemographic stratum, with its Wilson 95% confidence interval, sorted by share. The black tick marks the "
            f"share of the stratum in all {Ap} pooled. Strata with fewer than {small} {U} are not shown "
            f"({k(al + '.n_lt30', 'n')} of {k(al + '.K_all', 'n')}). The vertical dashed line marks the overall share "
            f"({k(al + '.prevalence', '1%')}).{grp}{src}") if small == 30 else (
            f"Figure 3a, {self.lab(al)}. Questions 1 and 2. The share of {self.cw(al)} in the {Ap} and in the A-SD strata, as in "
            f"the ESS article. Strata with fewer than {small} {U} are not shown.{grp}{src}")
        cap["fig3b"] = lambda al: (
            f"Figure 3b, {self.lab(al)}. Question 2. The stratum ARD of each A-SD stratum, its deviation from the EAR of its {A} "
            f"(in brackets), in percentage points. Rows: the {Ap}, ordered by EAR. Bottom row: the shared stratum ARD component "
            f"of each sociodemographic stratum, the mean of its column over the {Ap}. Red, above the EAR of the {A}. Blue, "
            f"below. Bold: the Wilson 95% confidence interval of the stratum, shifted by the EAR of its {A}, excludes zero "
            f"({k(al + '.d.dev_std_wilson', 'n')} of {k(al + '.d.K_std', 'n')}). Dotted outline: strata with fewer than {small} "
            f"{U}.{hatch(al, 'stratum ARD')}{src}")
        cap["fig3c"] = lambda al: (
            f"Figure 3c, {self.lab(al)}. Question 2. The stratum ARD modification component, γ, of each A-SD stratum in "
            f"percentage points: the observed share minus the share expected if the {A} only shifted the level, its EAR (in "
            f"brackets) plus the shared stratum ARD component. Where the shared component is positive, red means that the {A} "
            f"widens the difference and blue that it narrows it, and where it is negative, the reverse. Bold: |γ| beyond 1.96 "
            f"standard errors ({k(al + '.d.gamma_sig', 'n')} of {k(al + '.d.K_std', 'n')}). Dotted outline: strata with fewer "
            f"than {small} {U}.{hatch(al, 'modification component')}{src}")
        cap["figS1"] = lambda al: (
            f"Figure S1 (SI-B), {self.lab(al)}. The deviation of each A-SD stratum from the crude share of its {A} (in "
            f"brackets), which carries its composition, in percentage points. Rows and columns as in Figure 3b. Bold: the "
            f"Wilson 95% confidence interval of the stratum, shifted by the crude share of its {A}, excludes zero "
            f"({k(al + '.d.dev_crude_wilson', 'n')} of {k(al + '.K_all', 'n')}). Dotted outline: strata with fewer than {small} "
            f"{U}.{src}")
        cap["figS2"] = lambda al: (
            f"Figure S2 (SI-B), {self.lab(al)}. The stratum ARD modification components as observed and expected shares, a "
            f"panel for each sociodemographic stratum, the {Ap} as spokes ordered clockwise by EAR. Blue line, the {A} EAR. Green "
            f"line, the expected share, EAR plus the shared stratum ARD component. Black line, the observed share. The orange "
            f"area between the green and the black lines is the modification component. Filled dots and {A} codes in bold: "
            f"beyond 1.96 standard errors. Expected shares below zero are drawn at zero.{src}")
        cap["figS9"] = lambda al: (
            f"Figure S9 (S4 Text). Observed stratum shares (simple means, black) and shrunken predictions of the random-effects "
            f"MAIHDA (orange) of the A-SD strata, ordered by the shrunken prediction. Each vertical segment joins the values "
            f"of a stratum. Hollow markers: strata with fewer than {small} {U}. Dashed line: the overall share, the threshold of "
            f"the classification.{src}")
        return cap

    def tables_and_figures(self):
        sec = "Tables and figures"
        self.add("h2", sec, sec)
        tabs = {t["id"]: t for t in self.B.build()}
        figs = {}
        for fid, al, path in self.figures:
            figs.setdefault(fid, []).append((al, path))
        cap = self.captions()
        order = (["Table1", "fig1", "fig2", "Table2"] + [t for t in tabs if t.startswith("Table3")] + ["Table4", "Table5", "Table6",
                 "fig3a", "fig3b", "fig3c"] + [t for t in tabs if t.startswith("TableA")] + ["TableB", "figS1", "figS2", "TableS1",
                 "figS9", "TableSI3", "TableSI5"])
        for item in order:
            if item in tabs:
                self.add("table", tabs[item]["title"].split(".")[0], tabs[item])
            elif item in figs:
                for al, path in figs[item]:
                    self.add("figure", item + ("" if al is None else "_" + al), (path, cap[item](al)))

    # ---- analyst notes, provenance, references -------------------------------------------------------------------------
    def analyst_notes(self):
        sec = "Analyst notes"
        self.add("h2", sec, sec)
        if self.notes:
            for para in [x.strip() for x in self.notes.split("\n\n") if x.strip()]:
                self.add("p", sec, para)
        else:
            self.add("p", sec, "*None. Notes are drafted with keys and rendered with the toolkit in the delivery stage of an analysis "
                               "(hub/write_with_keys.py, --notes of hub/report_full.py).*")

    def provenance(self):
        sec = "Provenance"
        self.add("h2", sec, sec)
        items = [f"Specification: {k('meta.spec.file', 't')}, SHA-256 {k('meta.spec.sha256', 't')}, locked "
                 f"{k('meta.spec.locked_at', 'date')}."]
        for i, _ in enumerate(self.spec["source"].get("files") or []):
            items.append(f"Data file: {k(f'spec.source.files.{i}.path', 't')}, SHA-256 {k(f'spec.source.files.{i}.sha256', 't')}.")
        for o in self.outs:
            items.append(f"Stratum table of {self.lab(o['alias'])}: SHA-256 "
                         f"{k('meta.tables.' + o['alias'], 't')}.")
        items += [f"Toolkit: smaihda-hub {k('meta.toolkit.version', 't')}, commit {k('meta.toolkit.commit', 't')}, repository "
                  f"{k('meta.toolkit.repository', 't')}.",
                  f"Engine: smaihda {k('meta.engine.version', 't')}, commit {k('meta.engine.commit', 't')}, Python file SHA-256 "
                  f"{k('meta.engine.python_sha256', 't')}, R file SHA-256 {k('meta.engine.r_sha256', 't')}.",
                  f"Environment: Python {k('meta.python', 't')}, numpy {k('meta.numpy', 't')}, R {k('meta.R', 't')}.",
                  f"Results locked {k('meta.created', 'date')}."]
        if self.spec.get("rerun_of"):                                                               # F19, S2
            items.append(f"Rerun {k('meta.rerun_of.this_run', 't')}: it replaces run {k('meta.rerun_of.run', 't')}, delivered "
                         f"{k('meta.rerun_of.delivered', 'date')} with smaihda-hub {k('meta.rerun_of.release', 't')}, "
                         f"specification SHA-256 {k('meta.rerun_of.spec_sha256', 't')}.")
        for it in items:
            self.add("li", sec, it)
        self.add("h2", "References", "References")
        for r in REFERENCES:
            self.add("li", "References", r.replace("{engine}", str(self.R.res["meta"]["engine"]["version"])))

    def build(self):
        title = (k("spec.report.title", "t") if self.spec["report"].get("title") else k("meta.id", "t"))
        self.add("h1", "Title", f"Full analysis report: {title}")
        self.summary(); self.data(); self.methods(); self.results(); self.sensitivity(); self.checks()
        self.tables_and_figures(); self.analyst_notes(); self.provenance()
        return self.blocks


NOT_APPLICABLE = "Not applicable: the source does not report the strata by area."          # D5 (USER, decision 3)
SENS_NAMES_ONE = {"prevalence": "the overall share", "VPC_ASD_crude": "the crude VPC of the {Gp}",
                  "VPC_ASD_std_uncorr": "the uncorrected VPC* of the {Gp}", "VPC_ASD_std_corr": "the VPC* of the {Gp}",
                  "AUC": "the coAUC of the {Gp}", "AUC_s": "the coAUC* of the {Gp}"}


class ReportOne(Report):
    """F25 (v1.5.0, task item c; D5 of the plan): the full report of a design with one grouping, the areas alone or the
    sociodemographic strata alone. Questions 1, 3, 5 and 6 are answered for the groups, which are the cells of the engine;
    Questions 2 and 4 read NOT_APPLICABLE. No sentence names the level held at one value, and no key of Questions 2 and 4
    is written (hub/catalogue.py NOT_IN)."""

    def __init__(self, R, spec, figures=None, notes=None):
        super().__init__(R, spec, figures, notes)
        self.dz = specmod.design(spec)
        self.G, self.Gp = specmod.group_words(spec)
        if self.dz == "strata":                      # the single area is the nation: an area-period is a period
            self.AP, self.APp = self.P, self.Pp

    def grouping(self):
        return (f"the {self.Ap}, each {self.A} a group" if self.dz == "areas" else
                f"the strata, the combinations of {self.dimp}")

    def data(self):
        sec = "Data and strata"
        A, Ap, U, P, Pp, G, Gp = self.A, self.Ap, self.U, self.P, self.Pp, self.G, self.Gp
        self.add("h2", sec, sec)
        one = len(self.spec["period"]["periods"]) == 1
        pooled = "" if one else f"The {Pp} are pooled, so that each {G} combines the {U} of all {Pp} of the analysis. "
        tabs = ("" if self.dz == "strata" and one else
                f", Table B the national series by {P}" if self.dz == "strata" else
                f", Table A the {U} by {A} and {P}" + ("" if one else f" and Table B the national series by {P}"))
        self.add("p", sec, f"The groups are {self.grouping()}. The source does not report the strata by area, so the analysis "
                           f"has a single grouping. {pooled}Table 1 describes the analytical sample, Figure 1 the flow into it"
                           f"{tabs}. The data report of the package gives every check of the build.")
        bt = self.breaks_text()
        if bt:
            self.add("p", sec, bt)
        rt = self.rules_text()
        if rt:
            self.add("p", sec, rt)
        for o in self.outs:
            al = o["alias"]
            b, d = f"{al}.build.", f"{al}.d."
            t = (f"**{self.lab(al)}.** The analytical sample holds {self.c(al + '.N', self.Usg, U)} and counts "
                 f"{self.c(al + '.cases', self.cw(al, 'singular'), self.cw(al))} ({k(al + '.prevalence', '1%')}) in "
                 f"{k(al + '.K_all', 'n')} occupied {self.pl(al + '.K_all', G, Gp)} of {k(b + 'table_rows', 'n')}, "
                 + (f"from a single {P}. " if one else f"{self.c(b + 'n_periods_in_analysis', P, Pp)} pooled. "))
            if self.has(b + "checksum_pass"):
                t += ("The checksums of the specification hold. " if self.v(b + "checksum_pass") else
                      "The checksums of the specification do not hold. ")
            if not one:
                if self.v(b + "area_periods_nonreported"):
                    t += (f"Of the {self.c(b + 'area_periods', self.AP, self.APp)}, {k(b + 'area_periods_nonreported', 'n')} "
                          f"{self.pl(b + 'area_periods_nonreported', 'was', 'were')} not reported "
                          f"({k(b + 'nonreported_list', 'aplist')}). ")
                else:
                    t += f"All {self.c(b + 'area_periods', self.AP, self.APp)} were reported. "
            if self.v(b + "masked_n") > 0:
                what = (self.c(b + "area_periods_masking", self.AP, self.APp) if self.dz == "areas" else
                        self.c(b + "stratum_periods_masked", self.SP, self.SPp))
                t += (f"The publisher masked {what}, {self.c(b + 'masked_n', self.Usg, U)} "
                      f"({k(b + 'masked_share', '2%')} of the published total of {k(b + 'published_national_total', 'n')}), "
                      f"derived from the published national {'total' if self.dz == 'areas' else 'margins'}. "
                      f"{self.pl(b + 'masked_n', 'It is', 'They are')} left out of the main analysis (complete case)")
                t += (" and dropped in the sensitivity analyses. " if self.masking_run(al) else
                      ", and no sensitivity analysis of the masked cells was run. ")
            else:
                t += "No cell was masked. "
            built = self.built()
            if built:
                t += (f"The source publishes no totals: the hub builds the totals and margins as sums of the "
                      f"{'strata' if built == 'strata' else 'records'}, so that their reconciliation with the analysed "
                      f"{U} and their additivity test nothing. ")
            elif self.dz == "strata" and one:
                if self.v(b + "additivity_checked"):
                    t += ("The strata added up to the published national margin. " if self.v(b + "additivity_pass") else
                          "The strata did not add up to the published national margin. ")
            elif self.dz == "strata":
                t += (f"The strata added up to the published national margin in {k(b + 'additivity_pass', 'n')} of the "
                      f"{self.c(b + 'additivity_checked', P, Pp)} where every cell was visible. ")
            if self.v(b + "empty_strata"):
                t += (f"{k(b + 'empty_strata', 'n')} {self.pl(b + 'empty_strata', G + ' holds', Gp + ' hold')} no {U} once "
                      f"the masked cells are left out. ")
            if self.v(d + "n_below_minn"):
                t += (f"{k(d + 'n_below_minn', 'n')} of the {self.c(al + '.K_all', G, Gp)} {self.pl(d + 'n_below_minn', 'holds', 'hold')} "
                      f"fewer {U} than the minimum size of the engine, minn = {k('meta.settings.minn', 'n')} "
                      f"({self.c(d + 'N_below_minn', self.Usg, U)}). As in the engine, {self.pl(d + 'n_below_minn', 'it is', 'they are')} "
                      f"left out of the measures that give every {G} the same weight, the VPC* and the coAUC*. "
                      f"{self.pl(d + 'n_below_minn', 'It enters', 'They enter')}, with {self.pl(d + 'n_below_minn', 'its', 'their')} "
                      f"own share and Wilson interval, every measure that counts {U}: the crude shares, the crude VPC, the "
                      f"coAUC and the classification of Question 6. ")
            else:
                t += f"No {G} is below the minimum size of the engine, minn = {k('meta.settings.minn', 'n')}. "
            sm_ = self.spec["settings"]["small_stratum"]
            if self.v(d + "n_small"):
                t += (f"{k(d + 'n_small', 'n')} of the {self.c(al + '.K_all', G, Gp)} {self.pl(d + 'n_small', 'holds', 'hold')} "
                      f"fewer than {sm_} {U} (settings.small_stratum)"
                      + (f". {self.pl(d + 'n_small', 'It is', 'They are')} not drawn in Figure 3a or in the panels of the "
                         f"report sheet. " if self.dz == "strata" else ". "))
            else:
                t += f"No {G} holds fewer than {sm_} {U} (settings.small_stratum). "
            if self.has(b + "smallest_area"):
                t += f"The smallest {A}, {k(b + 'smallest_area', 't')}, held {self.c(b + 'smallest_n', self.Usg, U)}. "
            elif self.has(b + "smallest_sd"):
                t += f"The smallest stratum, {k(b + 'smallest_sd', 'stratum')}, held {self.c(b + 'smallest_n', self.Usg, U)}. "
            if o.get("benchmark"):
                t += (f"The benchmark is a share of {self.cw(al)} of at most {k(al + '.bm.value', '1%')}, met at or below it. "
                      f"Source of the benchmark: {k(al + '.bm.source', 't')}{stop(o['benchmark']['source'])} ")  # v1.6.0
                if o["benchmark"].get("published") is not None:
                    t += (f"It was stated for the published direction as {k(al + '.bm.published', '1%')} and is converted to "
                          f"the analysed case as 100% minus that value. ")
            self.add("p", sec, t.strip())
            if one or self.dz == "strata":
                continue
            flags = self.R.A.get("flags", {}).get(al) or []
            ft = (f"The anomaly rule of the data report compares the share of each {self.AP} in the national total of the "
                  f"{P} with the median share of the {A}. It flags {k(b + 'anomaly_flags', 'n')} "
                  f"{self.pl(b + 'anomaly_flags', self.AP, self.APp)}")
            if flags:
                parts = []
                for f_ in flags:
                    s_ = f"arrays.flags.{al}[area={f_['area']};period={f_['period']}]"
                    parts.append(f"{k(s_ + '.area_name', 't')} {k(s_ + '.period', 'period')} ({'low' if f_['direction'] == 'low' else 'high'}, "
                                 f"{k(s_ + '.ratio', '2')} times the median share)")
                ft += ": " + (", ".join(parts[:-1]) + " and " + parts[-1] if len(parts) > 1 else parts[0])
            ft += ". The flags are reported, not acted on (Table B). " + self.share_rule_text(b)
            self.add("p", sec, ft)

    def methods(self):
        sec = "Methods"
        U, G, Gp = self.U, self.G, self.Gp
        self.add("h2", sec, sec)
        self.add("p", sec,
                 f"The analysis applies Simple-Means MAIHDA (S-MAIHDA) as the S-MAIHDA preprint defines it, version 2, and reads "
                 f"the measures by the questions of the ESS preprint, version 2, Sections 2.3.1 and 2.3.2. The source does not "
                 f"report the strata by area, so the analysis has a single grouping, {self.grouping()}, kept intact. The {Gp} are "
                 f"the cells of the engine, every measure is computed from their observed shares, and no model is fitted for "
                 f"the main results. Questions 2 and 4 of the ESS preprint need the strata reported by area and are not "
                 f"applicable. The engine is smaihda {k('meta.engine.version', 't')} in Python. Its R version recomputes every "
                 f"point estimate as an independent check."
                 + ("" if specmod.unit_is_person(self.spec) else
                    f" The counts are of {U}, not of persons: a person can be counted more than once, so that the "
                    f"measures describe {U}."))
        self.add("p", sec,
                 f"General contextual effect (Table 4). The standardised variance partition coefficient, VPC*, of the {Gp} is "
                 f"computed as if all {Gp} had the same size and corrected for binomial noise. The coAUC* is the contextual "
                 f"area under the ROC curve with every {G} of the same size.")
        self.add("p", sec,
                 f"Discriminatory accuracy. The coAUC counts every {self.Usg} once, with the {Gp} at their observed sizes. At "
                 f"the threshold of the crude overall share, the {Gp} at or above it are classified as high risk, and the "
                 f"sensitivity, specificity, positive predictive value, false negatives and false positives follow. The "
                 f"coAUC* and the coAUC are rated with the bands of Table 5 (Table 1 of the S-MAIHDA preprint, after Merlo, "
                 f"Wagner and Leckie), an approximate guide.")
        self.add("p", sec,
                 f"Uncertainty (ESS preprint, Section 2.4, and S2 Text, B.6). The {Gp} are the observed set, not a sample of "
                 f"exchangeable contexts. The 95% confidence intervals come from the within-context bootstrap: the {Gp} are "
                 f"held fixed and the {U} are resampled within each {G}, B = {k('meta.settings.B', 'n')} "
                 f"{'replicate' if self.spec['settings']['B'] == 1 else 'replicates'} with seed {k('meta.settings.seed', 't')}, "
                 f"and the percentile intervals are recentred on the estimate and truncated. The minimum size of the engine "
                 f"is minn = {k('meta.settings.minn', 'n')}: a measure that gives every {G} the same weight uses the {Gp} with "
                 f"at least minn {U}, and a measure that counts {U} uses every {G} (smaihda, note of version 1.6.2)."
                 + (" " + small_sentence(self.spec, [f[0] for f in self.figures]) if self.figures and
                    small_sentence(self.spec, [f[0] for f in self.figures]) else ""))
        mt = list((self.spec.get("masking") or {}).get("sensitivity") or [])
        ex = [x["tag"] for x in self.spec.get("sensitivity_extra") or []]
        ran = {t_ for o in self.outs for t_ in self.sens_tags(o["alias"])}
        lst = [t_ for t_ in mt + ex if t_ in ran]
        masked = [o for o in self.outs if self.v(o["alias"] + ".build.masked_n") > 0]
        cells_ = self.APp if self.dz == "areas" else self.SPp
        if masked:
            t = f"Masked cells. The main analysis is complete case: the masked {cells_} are left out. "
            if lst:
                t += f"The sensitivity analyses ({', '.join(lst)}) are described with Table SI-3. "
            nr = [t_ for t_ in mt if any(t_ not in self.sens_tags(o["alias"]) for o in masked)]
            if nr:
                why = (f"leaving out the {self.Ap} with masking equals the main analysis" if self.dz == "areas" else
                       f"leaving out the {self.Pp} with masked strata would leave nothing to analyse")
                t += f"The sensitivity analyses of the masked cells ({', '.join(nr)}) were not run: with a single {self.P}, {why}. "
        else:
            t = (f"Masked cells. No cell was masked, so the main analysis leaves nothing out"
                 + (f", and the sensitivity analyses of the masked cells ({', '.join(mt)}) were not run. " if mt else ". "))
            if lst:
                t += f"The sensitivity analyses ({', '.join(lst)}) are described with Table SI-3. "
        self.add("p", sec, t.strip())

    def results(self):
        sec0 = "Results"
        A, Ap, U, Gp = self.A, self.Ap, self.U, self.Gp
        self.add("h2", sec0, "Results by question")
        self.add("p", sec0, f"The answers follow Section 3 of the ESS preprint, for each outcome. Table 6 gives every measure with its "
                            f"95% confidence interval.")
        Q = [("Question 1", f"How much do the averages differ between the {Gp}?", self.q1),
             ("Question 2", "Do the areas only shift the share, or do they also change the sociodemographic differences?", None),
             ("Question 3", f"How much of the individual heterogeneity is structured by the {Gp}?", self.q3),
             ("Question 4", "Where does the inequality between the strata lie?", None),
             ("Question 5", f"How well are {U} classified by the {Gp}?", self.q5),
             ("Question 6", f"What would be reached, and what would be left out, by a strategy directed at the high-risk {Gp}?", self.q6)]
        for qid, qtext, fn in Q:
            self.add("h3", qid, f"{qid}. {qtext}")
            if fn is None:
                self.add("p", qid, NOT_APPLICABLE)
                continue
            for o in self.outs:
                self.add("p", qid, f"**{self.lab(o['alias'])}.** " + fn(o["alias"]))

    def q1(self, p):
        d, G, Gp = p + ".d.", self.G, self.Gp
        if self.dz == "areas":
            t = (f"The crude share of {self.cw(p)} was {k(p + '.prevalence', '1%')} and ranged from {k(d + 'crude_min', '1%')} in "
                 f"{k(d + 'crude_min_area', 't')} to {k(d + 'crude_max', '1%')} in {k(d + 'crude_max_area', 't')}, "
                 f"{k(d + 'crude_ratio', '2')} times as high (Table 1, Figure 3a). ")
        else:
            t = (f"The crude share of {self.cw(p)} was {k(p + '.prevalence', '1%')} and ranged from {k(d + 'sd_pooled_min', '1%')} "
                 f"({k(d + 'sd_pooled_min_sd', 'stratum')}) to {k(d + 'sd_pooled_max', '1%')} ({k(d + 'sd_pooled_max_sd', 'stratum')}) "
                 f"(Table 1, Figure 3a). ")
        t += (f"The reference p*, the plain mean of the shares of the {Gp} with at least minn {self.U}, was "
              f"{k(p + '.pstar', '1%')} (Table 6).")
        if self.has(p + ".bm.value"):
            b = p + ".bm."
            if self.v(b + "met") and round(self.v(b + "diff_abs"), 1) == 0:
                t += f" The overall share lay at the benchmark of {k(b + 'value', '1%')}, which meets it."
            elif self.v(b + "met"):
                t += f" The overall share met the benchmark of {k(b + 'value', '1%')}: it lay {k(b + 'diff_abs', '1')} points below it."
            else:
                t += f" The overall share did not meet the benchmark of {k(b + 'value', '1%')}: it lay {k(b + 'diff_abs', '1')} points above it."
            sm = b + "strata_met"                                                                         # F27
            t += f" Of the {self.c(p + '.K_all', G, Gp)}, {self.none_or(sm)} met it by {self.its(sm)} share."
        return t

    def q3(self, p):
        Gp = self.Gp
        return (f"The VPC* of the {Gp} was {k(p + '.VPC_ASD_c', '1%')} (Table 6). Read as proposed by Tjur, the {self.cw(p)} "
                f"were in {Gp} whose share was on average {k(p + '.VPC_ASD_c', '1')} points higher than that of the {Gp} of the "
                f"non-cases, the reading of the corrected VPC* where all {Gp} have the same size and there is no binomial "
                f"noise. By the categorisation of Table 5, the coAUC* rated the general contextual effect of the {Gp} as "
                f"{k(p + '.band.AUC_s', 't')}, with a coAUC* of {k(p + '.AUC_s', 'CI1%')}.")

    def q5(self, p):
        return (f"The {self.Gp} separated the {self.cw(p)} from the non-cases with a coAUC of {k(p + '.AUC', 'CI1%')}, rated "
                f"{k(p + '.band.AUC', 't')} by the categorisation of Table 5 (Table 6).")

    def q6(self, p):
        U, cw, d, G, Gp = self.U, self.cw(p), p + ".d.", self.G, self.Gp
        return (f"At the overall share of {k(p + '.prevalence', '1%')}, {k(d + 'flag_n', 'n')} of the "
                f"{self.c(p + '.K_all', G, Gp)} {self.pl(d + 'flag_n', 'was', 'were')} classified as high risk. "
                f"{self.pl(d + 'flag_n', 'It', 'They')} held {k(d + 'flag_share_individuals', '1%')} of the {U} and "
                f"{k(d + 'flag_share_cases', '1%')} of the {cw}, a sensitivity of {k(p + '.sens', '1%')}, with a specificity of "
                f"{k(p + '.spec', '1%')} and a positive predictive value of {k(p + '.ppv', '1%')}. Of the {cw}, "
                f"{k(d + 'FN_share', '1%')} were in {Gp} classified as low risk (false negatives, {k(d + 'FN', 'n')} of "
                f"{k(p + '.cases', 'n')}). Of the non-cases, {k(d + 'FP_share', '1%')} were in {Gp} classified as high "
                f"risk (false positives, {k(d + 'FP', 'n')} of {k(d + 'noncases', 'n')}).")

    def sensitivity(self):
        sec = "Sensitivity analyses"
        self.add("h2", sec, sec)
        rows = self.R.A.get("sensitivity") or []
        sp = self.spec
        defines = bool((sp.get("masking") or {}).get("sensitivity") or sp.get("sensitivity_extra") or sp.get("weights"))
        if not defines and not any(r["tag"] != "H1" for r in rows):
            self.add("p", sec, "The specification defines no sensitivity analysis.")
            return
        name = lambda m: SENS_NAMES_ONE.get(m, "a measure").replace("{Gp}", self.Gp)
        for o in self.outs:
            al = o["alias"]
            if not self.has(f"{al}.sens.max_change"):
                if self.v(al + ".build.masked_n") > 0 and specmod.single_period(sp):
                    self.add("p", sec, f"**{self.lab(al)}.** No version of the sensitivity analyses applies to this outcome: "
                                       f"with a single {self.P}, the handling of its masked cells would equal the main "
                                       f"analysis or leave nothing to analyse, and no other version names it.")
                elif self.v(al + ".build.masked_n") > 0:
                    self.add("p", sec, f"**{self.lab(al)}.** No version of the sensitivity analyses applies to this outcome: "
                                       f"the specification names no handling of its masked cells and no other version.")
                else:
                    self.add("p", sec, f"**{self.lab(al)}.** No version of the sensitivity analyses applies to this outcome, "
                                       f"since it has no masked cells and no other version names it.")
                continue
            t = (f"**{self.lab(al)}.** Over the versions of Table SI-3, the largest change of a measure of Table 6 from the main "
                 f"analysis was {k(al + '.sens.max_change', '1')} points, in {name(self.v(al + '.sens.max_change_measure'))} "
                 f"under {k(al + '.sens.max_change_version', 't')}.")
            tags = [r["tag"] for r in rows if r["outcome"] == al and r["tag"] != "H1"]
            per = [f"{tg} {k(f'{al}.sens.{tg}.max_change', '1')} points ({name(self.v(f'{al}.sens.{tg}.max_change_measure'))})"
                   for tg in tags if self.has(f"{al}.sens.{tg}.max_change")]
            if len(per) > 1:
                t += " By version, the largest change was " + ", ".join(per[:-1]) + " and " + per[-1] + "."
            self.add("p", sec, t)

    def checks(self):
        sec = "Checks"
        self.add("h2", sec, sec)
        items = []
        if self.has("build.period_count_test_pass"):
            nk = f"{self.outs[0]['alias']}.build.n_periods_in_analysis"
            n, ns = self.v(nk), self.v("periods.n")
            src = "" if n == ns else f" of the {k('periods.n', 'n')} {self.pl('periods.n', self.P, self.Pp)} of the source"
            head = (f"The {self.P} of the analysis is that" if n == 1 else f"The {self.Pp} of the analysis are those")
            items.append(f"{head} of the specification ({k(nk, 'n')}{src if src else ' ' + self.pl(nk, self.P, self.Pp)}): "
                         + ("passed." if self.v("build.period_count_test_pass") else "failed."))
        for o in self.outs:
            al = o["alias"]
            if self.has(f"{al}.build.checksum_pass"):
                items.append(f"{self.lab(al)}: the checksums of the specification ({self.Gp}, {self.U}, cases and share) "
                             + ("hold." if self.v(f"{al}.build.checksum_pass") else "do not hold."))
        if self.has("R.all_agree_8dp"):
            items.append("Python and R: every point estimate agrees to 8 decimals" + ("." if self.v("R.all_agree_8dp") else ": no, the run stops.")
                         + f" Interval limits differ by at most {self.dmax('R.max_interval_limit_diff')} points, since the engines "
                           f"draw different random streams.")
        if self.has("re.auc_diff_max"):
            items.append(f"Random-effects MAIHDA (S4 Text, Table S1, Figure S9): the coAUC of the {self.Gp} differs from the "
                         f"simple means by at most {self.dmax('re.auc_diff_max')} points, and the sensitivity, specificity and "
                         f"positive predictive value by at most {self.dmax('re.cls_diff_max')} points.")
        if self.R.A.get("bootstrap"):
            items.append("Intervals (Table SI-5): the within-context intervals against the raw percentile intervals"
                         + (f" and the cluster bootstrap by {self.A}." if self.dz == "areas" else "."))
        items.append("The figures draw only stored values: every value drawn and every number printed is checked against the "
                     "locked file (hub/check_report.py --figures).")
        for it in items:
            self.add("li", sec, it)

    def captions(self):
        Gp, U = self.Gp, self.U
        small = self.spec["settings"]["small_stratum"]
        src = f" Source: {k('spec.source.dataset', 't')}, {specmod.source_verb(self.spec)} {k('build.extract_date', 'date')}."
        cap = {}
        cap["fig1"] = lambda al: f"Figure 1. Flow into the analytical sample. The counts are those of the locked file.{src}"
        cap["fig3a"] = lambda al: (
            f"Figure 3a, {self.lab(al)}. Question 1. The share of {self.cw(al)} in the {Gp}, a row for each {self.G}, ordered "
            f"by share. Dot, the share with its Wilson 95% confidence interval. The vertical dashed line marks the overall "
            f"share ({k(al + '.prevalence', '1%')})."
            + (f" Strata with fewer than {small} {U} are not shown ({k(al + '.n_lt30', 'n')} of {k(al + '.K_all', 'n')})."
               if self.dz == "strata" else "") + src)
        cap["figS9"] = lambda al: (
            f"Figure S9 (S4 Text). Observed shares (simple means, black) and shrunken predictions of the random-effects "
            f"MAIHDA (orange) of the {Gp}, ordered by the shrunken prediction. Each vertical segment joins the observed "
            f"share and the shrunken prediction of the same {self.G}. Hollow markers: {Gp} with fewer than {small} {U}. Dashed line: the overall share, the threshold of the "
            f"classification.{src}")
        return cap

    def tables_and_figures(self):
        sec = "Tables and figures"
        self.add("h2", sec, sec)
        tabs = {t["id"]: t for t in self.B.build()}
        figs = {}
        for fid, al, path in self.figures:
            figs.setdefault(fid, []).append((al, path))
        cap = self.captions()
        order = (["Table1", "fig1", "Table4", "Table5", "Table6", "fig3a"] + [t for t in tabs if t.startswith("TableA")]
                 + ["TableB", "TableS1", "figS9", "TableSI3", "TableSI5"])
        for item in order:
            if item in tabs:
                self.add("table", tabs[item]["title"].split(".")[0], tabs[item])
            elif item in figs:
                for al, path in figs[item]:
                    self.add("figure", item + ("" if al is None else "_" + al), (path, cap[item](al)))


def report_class(spec):
    """F25: the full report of the design of the spec."""
    return ReportOne if specmod.one_grouping(spec) else Report


def formula_strings(R, spec):
    """Every formula span that the full report and its tables hold for this spec (hub/check_report.py)."""
    rp = report_class(spec)(R, spec)
    rp.build()
    return rp.B.formulas


# ---- rendering ---------------------------------------------------------------------------------------------------------
def render(R, blocks):
    """Renders every template. Returns the rendered blocks and the key rows."""
    out, rows = [], []

    def r(text, section):
        txt, rr = W.render_passage(R, text, section)
        rows.extend(rr)
        return txt
    for kind, sec, c in blocks:
        if kind == "table":
            t = dict(c)
            t["title"] = r(c["title"], sec)
            t["head"] = [[(r(x, sec), sp) for x, sp in hr] for hr in c["head"]]
            t["body"] = [dict(section=r(b["section"], sec)) if isinstance(b, dict) else [r(x, sec) for x in b] for b in c["body"]]
            t["note"] = r(c["note"], sec)
            out.append((kind, sec, t))
        elif kind == "figure":
            out.append((kind, sec, (c[0], r(c[1], sec))))
        else:
            out.append((kind, sec, r(c, sec)))
    return out, rows


def to_markdown(blocks):
    L = []
    for kind, sec, c in blocks:
        if kind == "h1":
            L += [f"# {c}", ""]
        elif kind == "h2":
            L += [f"## {c}", ""]
        elif kind == "h3":
            L += [f"### {c}", ""]
        elif kind == "p":
            L += [c, ""]
        elif kind == "li":
            L.append(f"- {c}")
        elif kind == "table":
            if L and L[-1].startswith("- "):
                L.append("")
            L += [T.md(c), ""]
        elif kind == "figure":
            if L and L[-1].startswith("- "):
                L.append("")
            L += [f"![{sec}]({os.path.basename(c[0])})", "", c[1], ""]
    md = "\n".join(L)
    md = re.sub(r"(\n- [^\n]*)\n(?!- |\n)", r"\1\n\n", md)
    return md.rstrip() + "\n"


INLINE = re.compile(r"(\*\*|<sub>|</sub>|<sup>|</sup>|<span class=\"formula\">|</span>)")


def _runs(par, text, size=None):
    """Writes text with **bold**, <sub>, <sup> and formula spans as runs of a docx paragraph; a text wholly in single
    asterisks is italic. A single asterisk inside a text is part of a term (p*, coAUC*) and is written as it stands."""
    from docx.shared import Pt
    bold = sub = sup = False
    ital = len(text) > 2 and text.startswith("*") and text.endswith("*") and not text.startswith("**")
    if ital:
        text = text[1:-1]
    for tok in INLINE.split(html.unescape(text) if "&" in text else text):
        if tok == "**":
            bold = not bold
        elif tok in ("<sub>", "</sub>"):
            sub = tok == "<sub>"
        elif tok in ("<sup>", "</sup>"):
            sup = tok == "<sup>"
        elif tok in ('<span class="formula">', "</span>"):
            continue
        elif tok:
            run = par.add_run(tok)
            run.bold, run.italic = bold or None, ital or None
            run.font.subscript, run.font.superscript = sub or None, sup or None
            if size:
                run.font.size = Pt(size)


def to_docx(blocks, path):
    from docx import Document
    from docx.enum.section import WD_ORIENT
    from docx.shared import Cm, Pt
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(10.5)
    sec0 = doc.sections[0]
    sec0.page_width, sec0.page_height = Cm(21.0), Cm(29.7)
    for s in (sec0,):
        s.left_margin = s.right_margin = Cm(2.0)
        s.top_margin = s.bottom_margin = Cm(2.0)
    landscape = False

    def orient(land):
        nonlocal landscape
        if land == landscape:
            return
        s = doc.add_section()
        if land:
            s.orientation, s.page_width, s.page_height = WD_ORIENT.LANDSCAPE, Cm(29.7), Cm(21.0)
        else:
            s.orientation, s.page_width, s.page_height = WD_ORIENT.PORTRAIT, Cm(21.0), Cm(29.7)
        s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2.0 if not land else 1.5)
        landscape = land
    for kind, sec, c in blocks:
        if kind in ("h1", "h2", "h3"):
            orient(False) if kind == "h2" else None
            _runs(doc.add_heading(level={"h1": 0, "h2": 1, "h3": 2}[kind]), c)
        elif kind == "p":
            _runs(doc.add_paragraph(), c)
        elif kind == "li":
            _runs(doc.add_paragraph(style="List Bullet"), c)
        elif kind == "table":
            ncol = sum(sp for _, sp in c["head"][0])
            orient(ncol > 7)
            _runs(doc.add_paragraph(), f"**{c['title']}**", 9)
            tb = doc.add_table(rows=0, cols=ncol)
            tb.style = "Table Grid"
            size = 7 if ncol > 7 else 8
            for hr in c["head"]:
                cells = tb.add_row().cells
                j = 0
                for txt, sp in hr:
                    if sp > 1:
                        cells[j].merge(cells[j + sp - 1])
                    _runs(cells[j].paragraphs[0], f"**{txt}**" if txt else "", size)
                    j += sp
            for b in c["body"]:
                cells = tb.add_row().cells
                if isinstance(b, dict):
                    m = cells[0].merge(cells[-1])
                    _runs(m.paragraphs[0], f"*{b['section']}*", size)
                else:
                    for j, x in enumerate(b):
                        _runs(cells[j].paragraphs[0], x, size)
            _runs(doc.add_paragraph(), c["note"], 8)
        elif kind == "figure":
            png, caption = c
            from PIL import Image
            with Image.open(png) as im:
                w, h = im.size
            maxw, maxh = (16.5, 22.0)
            width = min(maxw, maxh * w / h)
            orient(False)
            doc.add_picture(png, width=Cm(width))
            _runs(doc.add_paragraph(), caption, 8.5)
    doc.save(path)
    return path


def run(spec_path, outdir, notes_path=None, figures=None):
    spec = specmod.load(spec_path)
    specmod.check_lock(spec_path, outdir if os.path.exists(specmod.lock_path(spec_path, outdir)) else None)
    pid = spec["id"]
    with open(os.path.join(outdir, f"{pid}_results_locked.json"), encoding="utf-8") as f:
        R = K.Results(json.load(f), spec)
    if figures is None:
        from hub import figures as figmod
        _, figures, _ = figmod.run(spec_path, outdir)
    notes = None
    if notes_path:
        with open(notes_path, encoding="utf-8") as f:
            notes = f.read()
    blocks = report_class(spec)(R, spec, figures, notes).build()
    rendered, rows = render(R, blocks)
    md_path = os.path.join(outdir, f"{pid}_full_report.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(to_markdown(rendered))
    keys_path = os.path.join(outdir, f"{pid}_keys.csv")
    with open(keys_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=W.FIELDS)
        w.writeheader()
        w.writerows(rows)
    docx_path = to_docx(rendered, os.path.join(outdir, f"{pid}_full_report.docx"))
    return spec, dict(md=md_path, docx=docx_path, keys=keys_path, n_keys=len(rows))


def main(argv=None):
    ap = argparse.ArgumentParser(description="The full analysis report")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--notes", default=None, help="the analyst notes, a passage written with keys")
    a = ap.parse_args(argv)
    try:
        _, files = run(a.spec, a.out, a.notes)
    except specmod.SpecError as e:
        print(f"STOP: {e}", file=sys.stderr)
        return 1
    for kx, v in files.items():
        print(f"{kx}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
