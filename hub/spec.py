"""
hub/spec.py: the analysis specification <ID>_spec.yaml. Loading, defaults, validation and locking.

New in the hub (no VT counterpart: the VT package held these choices in its programs and its
decision note). The default settings are those of ESS v1.39 and of the VT package (S2, S6):
minn 10, B 2000, seed 2026, within-context bootstrap, recentred and truncated percentile
intervals, classification threshold at the crude overall share.

Locking: the approved spec file is validated and hashed (SHA-256 of its bytes), and the hash, the
time, the version of the hub (VERSION) and the commits of the toolkit and the engine are written to <ID>_spec.lock.json beside it or
in an output folder. An invalid spec is refused and not locked. Every later stage checks the spec
against the lock and stops on a mismatch.

Sensitivity analyses (hub/sensitivity.py): masking.sensitivity lists the masking handlings H2 to H6 (VT
SI-3a); sensitivity_extra lists further versions, each a transformation of numerator and denominator of the
reported stratum-periods, stated as measures of the source to add (plus) and subtract (minus), with an
optional floor; weights lists survey-weight versions of a stratum table that carries the engine's four weight
sums per stratum (<prefix>_sum, _cases, _sq_cases, _sq_noncases; ESS SI-3). The main analysis is unweighted.

Words of the reports (optional; hub/report_sheet.py and hub/report_full.py write every sentence by rule from them):
units (singular, plural; default individual, individuals), outcomes[].case_words (singular, plural; default case,
cases), period.label and period.plural (the period in words; default period, periods; both or neither; V7, V23),
sociodemographic[].label (the dimension in words; default its name), area categories and sociodemographic
categories (display: label in tables; text: words in running text), report.title, report.case_definition (one
sentence that defines a case), report.data_note (sentences on the unit and the source), figures.category_order (the
order of the categories of a dimension in the figures, by label).

twin_dimension (optional): the sociodemographic dimension, by its name, over which hub/derived.py forms
the pair of the most evident modifications (rule D5). It must have two categories, or the spec is refused.
Without it, the first dimension is used when it has two categories (source DEFAULT); otherwise no pair is
formed (Johan, 2026-11-20).

The scope of v1.0.0 (Johan, 2026-11-21): where a spec departs from what v1.0.0 is built and tested for, validation
refuses it with a message that names the question for the user, and run_analysis.py warns (scope_warnings()):
  V1. report_language must be en (the reports are written in English; sv is a request for a later version).
  V2. Every outcome needs higher_is_worse: true (the classification of high-risk strata and the wording of the reports
      assume that a higher share is worse; otherwise the unfavourable case is analysed instead).
  V3. At least two areas in designs two_level and areas; a single area is refused, and its message points to design
      strata, the sociodemographic strata alone (v1.5.0, V25).
  V4. period.pooled false and a primary masking handling other than complete_case are refused with their questions.
  V5. scope_warnings(): areas, sociodemographic strata or outcomes beyond the ranges whose layout the tests have
      rendered (TESTED) give a warning in the analysis log, not a stop, with the question of how the report sheet and
      the figures should present them.
  V6. outcomes[].benchmark (optional; Johan, 2026-11-21): a benchmark (target) share for the analysed case, where a
      higher share is worse, so that it is met at or below it: value, a share from 0 to 100 (percent), and source, where
      it comes from in words. A benchmark stated for the published direction (at least 80% completed within 90 days)
      is converted by the analysis chat to the case (at most 20% long waits) and recorded with published: value (the
      stated share, 0 to 100) and wording (the statement in words); value must then be 100 minus published.value.
      Anything else is refused at locking with its question.
  V7. period.plural (Johan's review of 65c3feb, 2026-11-22): the plural of the period word, as units and the area have
      theirs, so that no sentence forms it by adding an s to the label ("census", "censuses"). Required with the label
      from v1.4.0 (V23); a specification without either has period, periods.
  V8. combination() (Johan's review of f447220, 2026-11-22): the words for a combination of two words of the spec, the
      hyphenated compound where both are single words ("region-month", "region-months", "stratum-months"), and
      "combination of <first> and <second>" where either has more than one word ("combinations of European country and
      census"), since a hyphen that joins a word of more than one word reads as joining its last word only ("European
      country-census"). asd_words(): "region-sociodemographic (A-SD)" where the area is a single word, else the generic
      term of the ESS preprint, "area-sociodemographic". Every spec of the tests has single words, so that no earlier
      output changes.
  V10. settings.threshold (v1.1.0; Johan, STOP A of 2026-11-23): the hub classifies the high-risk strata at the crude
      overall share only (hub/run_engine.py), and a spec with another threshold is refused at locking with its question,
      where v1.0.x stopped only when the engine ran.
  V11. report_language (v1.1.0, item 6): en or sv, the language of the report sheet; the full report, the data report,
      the analysis log and the keys files are in English. With sv, the Swedish words of the sheet are required (sv_problems()).
  V12. source.profile (v1.1.0, item 5): the name of a profile of profiles/ or the path of a profile file, validated against
      the schema of hub/profile.py; its SHA-256 is locked with the spec and checked by check_lock().
  V13. outcomes[].outside_grid (v1.2.0, item 4): the declaration of units in the published totals outside the stratum
      grid, with meaning, source, n and cases; validated by outside_grid_problems(), and n and cases required at locking.
  V14. source.breaks (v1.3.0, Q3; Johan, STOP A of 2026-11-24): the known breaks in the reporting of the source, each
      {areas: all or a list of areas, first_period, event, source}, with sv: {event} for a Swedish sheet; the areas are
      areas of the spec (label or code) and first_period a period of the spec. Reported, never acted on.
  V15. exclude_area_periods (v1.3.0, Q4 and A8; Johan, STOP A of 2026-11-24): area-periods left out of the analysis on
      the user's explicit decision, each {area, period, reason, source}, with sv: {reason} for a Swedish sheet; the area
      and the period of the spec, a reason and a source in words, each pair once. The build treats a left-out area-period
      as one that the publisher did not report, and the reports name it apart, with its reason and source. v1.4.0 (B6,
      the known defect of v1.3.0): period all leaves an area out as a whole, as one entry for each period does, also
      with one period; the area leaves the stratum tables and the engine (left_out_areas()). Fewer than two areas left
      is refused with its question.
  V16. status (v1.3.0, S1 and A6): preliminary or final, default final; the draft of stage 1 writes it as a commented
      line with its question, so that the field enters the spec only when the user writes it (review of STOP V).
  V17. rerun_of (v1.3.0, S2): the delivery that a rerun replaces, {spec_sha256, release, delivered, run, changes}: the
      SHA-256 of its locked spec, its release (v<x>.<y>.<z>), the date of its delivery, its run number (1 for the first
      delivery) and what changed, in words. The package of the rerun is <ID>_r<run + 1>_package.
  V18. quoted_texts() (v1.3.0, D4 and C1): every text of the spec that a report may write, with its path. Their numbers
      are accepted inside their span only (hub/check_numbers.py, hub/check_report.py), and lock() refuses a text that
      the style checks of the reports refuse (hub/check_report.py text_style()), naming the field and the word.
      v1.6.0 (task item 1.2; D21 of the plan): in a design with one grouping, text_problems() also applies the terms
      of C32 (hub/check_report.py one_grouping_terms()) to every quoted text, English and Swedish, so that a text
      naming the level held at one value is refused at locking, with its question, and warned by stage1, before any
      estimate; before, the run stopped at C32 of the full report. The citations (CITATION_PATHS: the dataset in both
      languages and the sources of the benchmark, the breaks, the left-out area-periods and outside_grid) are set
      aside, since a published title cannot be rewritten; C32 sets aside their rendered text (citation_spans()). In
      every design, a text in braces that is not a temporary citation is refused too (C34), and
      tests/unit/test_text_rules.py holds each rule of the reports that reads the text against the locking.
  V19. source.documents (v1.4.0, R3): the files that describe the data, each {path, description, licence} with an
      optional sha256 and url; listed with their SHA-256 in the data report and the analysis log, and copied into the
      package where their licence allows redistribution, otherwise referenced.
  V24. mode, rules and rules_applied (v1.4.0, J5): the mode of the analysis chat (exceptions or steps; a specification
      without it has the flow of v1.3.0, steps), the default rule of the request for each case that only the data show
      (rules.no_stratum_reaches_minn: stop or minn_1; rules.outside_grid: stop or declare; default stop), and each rule
      that the chat applied with its case (rules_applied), recorded in the analysis log and the full report.
  V23. v1.4.0, after the review of STOP B (Johan, 2026-12-05): the code forms no plural. units, area, period and each
      outcomes[].case_words give the singular and the plural (units, case words and period may be left out as a whole:
      individual, individuals; case, cases; period, periods). A missing plural is refused with its question, and so is
      an English plural that is the singular with an s where the singular ends in a consonant and y, or in s, x, z, ch or
      sh ("countys", "censuss"). The analysis chat writes the singular and the plural of every word, as it writes the
      Swedish words, which keep both forms (kontakt, kontakter; region, regioner).
  V22. units.person (v1.4.0, W2): true or false, default true; false writes one sentence in the Methods of the full
      report and on the data line of the report sheets, that the counts are of the unit and not of persons.
  V21. settings.anomaly_share (v1.4.0, Q1): {z, min_pp}, default {z: 3, min_pp: 5}, the limits of the anomaly rule on
      the share of cases (hub/build_strata.py share_flags(): the difference from the national share of the period,
      against its median for the area).
  V20. source.unreported_expected (v1.4.0, R3): the area-periods that the source says are not reported, each {area,
      periods (a list or all), source}; the build compares them in both directions with the area-periods coded as not
      reported in every cell, and a difference stops (hub/build_strata.py B25).
  V25. design (v1.5.0, task item a; D1 of the plan, USER 2026-12-06): two_level (the default, areas crossed with
      sociodemographic strata, the design of v1.4.0), areas (the areas alone) or strata (the sociodemographic strata
      alone), each with at least two groups. In areas the spec has no sociodemographic dimension, and with_defaults()
      gives it an empty list: each area is one cell of the engine (one sociodemographic stratum, code 1). In strata the
      spec has no area, and with_defaults() gives it one internal area (INTERNAL_AREA, code 1, never written in a
      report): the strata are the cells of the engine (D2). design_problems() refuses, each with its question: in
      areas a dimension, twin_dimension, figures.category_order, figures.examples, figures.colour_group, area.group,
      outcomes[].outside_grid and rules.outside_grid declare (a field that changes no output is refused, check 11 of
      the review); in strata an area block, exclude_area_periods, twin_dimension, figures.category_order (the review of
      STOP B, F2), figures.examples, figures.colour_group, source.unreported_expected, source.breaks with named areas,
      no dimension and fewer than two strata; in two_level
      a spec without a dimension. The sensitivity analyses of masked cells that apply (D4): H2 to H6 in two_level, H6
      in areas, H5 in strata, which are also the defaults of each design. V3 keeps its refusal of a single area in
      two_level, and its message points to design strata.
  V26. source.pdf_table (v1.5.0, task item d; D9 of the plan): the data file is the long CSV that hub/pdf_table.py read
      from a table of a published PDF. {pdf, sha256, profile, record, doi, page, table}: the PDF and its SHA-256
      (locked with the spec), the table profile (its SHA-256 locked with the spec by lock()), the record of the
      extraction, and the DOI, the page and the number of the table, which must equal those of the table profile.
      stage1 and run read the table again and stop where the CSV differs from it (hub/build_strata.py B28).
      v1.6.0 (4.4; D11, R2): source.pdf_table.profile is read by the rule of is_path() (hub/pdf_table.py
      resolve_profile()): a path for a drafted profile beside the specification, a name for an approved profile of
      profiles/tables/; a name not there is refused, and the SHA-256 of the PDF must equal the pdf_sha256 of the profile
      where it names one.
  V27. outcomes[].case_from (v1.5.0, D15; Johan, 2026-12-06): published (default), the count of outcomes[].case as the
      source publishes it, or complement, the denominator minus that count, which the reader forms row by row
      (hub/ingest.py complement(); case_measure() names it), for a published share where a higher share is better: the
      analysed case stays the unfavourable one (V2). A complement needs the denominator and a case other than it, both in
      source.measures where the spec lists them; each refusal names its question.
  V28. period.periods (v1.6.0, task item 1.1; D3 of the plan): a period is written with letters, digits, the hyphen,
      the en dash and the underscore, the characters that a key of Table A accepts after its selection (hub/keys.py
      K9). period_problems() refuses any other character (a space, a full stop, a slash) at locking, with its question,
      and stage1 warns of it; before, such a period left the keys of Table A unrendered.
  V29. outcomes[].denominator_definition (v1.6.0, task item 4.3; chat 2, e; D10): the denominator in words, a noun
      phrase as the source defines it, optional, from the row Denominator of the request; outcomes[].denominator stays
      the measure of the data. A text in quoted_texts(), so that the style rules and C32 apply to it at locking; a
      value that is not a text is refused with its question. The full report writes "Denominator: <text>." in the
      definition of the outcome in the Analysis summary (F29).
  V9. single_period() (v1.0.1, request 1; Johan, STOP A of 2026-11-23, rule b): with one period (a cross-section) an
      area-period is an area and a stratum-period a stratum, so area_period() and stratum_period() give the words of
      the area and of the stratum ("in 25 of the 25 areas", "the masked strata"), and the generators leave out the
      sentences whose subject is the area-periods, reported or not, and the anomaly rule (rule a). With more than one
      period nothing changes.
"""
import copy
import datetime
import hashlib
import json
import os
import re
import subprocess

import yaml

from hub import profile as profmod

HUB_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DEFAULT_SETTINGS = {
    "minn": 10,
    "B": 2000,
    "seed": 2026,
    "bootstrap": "within-context",
    "interval": "recentred and truncated percentile",
    "threshold": "crude overall share",
    "small_stratum": 30,            # strata below this size are left out of the figures and of the ranges of the text (ESS)
    "anomaly": {"rule": "national_share", "low": 0.5, "high": 2.0},
    "anomaly_share": {"z": 3, "min_pp": 5},     # v1.4.0, Q1 (Johan, STOP A of 2026-12-04)
}
DEFAULT_MASKING = {"primary": "complete_case", "sensitivity": ["H2", "H3", "H4", "H5", "H6"]}
DESIGNS = ("two_level", "areas", "strata")                         # V25 (v1.5.0, task item a; D1)
DESIGN_MASKING = {"two_level": ["H2", "H3", "H4", "H5", "H6"], "areas": ["H6"], "strata": ["H5"]}   # D4
INTERNAL_AREA = {"variable": None, "label": "area", "plural": "areas", "internal": True, "margin": "national",
                 "categories": [{"label": "all", "code": 1}]}     # V25: the single area of design strata, never written
MODES = ("exceptions", "steps")                                   # V24 (v1.4.0, J5)
RULES = {"no_stratum_reaches_minn": ("stop", "minn_1"), "outside_grid": ("stop", "declare")}
DEFAULT_RULES = {"no_stratum_reaches_minn": "stop", "outside_grid": "stop"}
RULE_WORDS = {"no_stratum_reaches_minn": "minn set to 1, by the rule of the request for an area or a stratum that "
                                         "reaches minn in no stratum or area",
              "outside_grid": "the units outside the stratum grid declared with the meaning and the source of the request, "
                              "by its rule"}
MASKING_HANDLINGS = ("H2", "H3", "H4", "H5", "H6")     # hub/sensitivity.py (VT SI-3a)
TAG_RE = re.compile(r"^[A-Z][A-Z0-9]{1,5}$")

LANGUAGES = ("en", "sv")                 # V11 (v1.1.0): the language of the report sheet; the full report is in English
REQUIRED = ["id", "purpose", "level", "report_language", "source", "outcomes", "area",
            "sociodemographic", "period"]
ID_RE = re.compile(r"^[A-Z0-9]+-\d{8}-[a-z0-9][a-z0-9-]*$")
ALIAS_RE = re.compile(r"^[a-z]{2,3}$")
PERIOD_RE = re.compile(r"^[\w\-–]+$")                                     # V28 (v1.6.0): letters, digits, - – _
RESERVED_ALIASES = {"sd", "re"}          # sd.labels, sd.words, re.* of the key catalogue (hub/catalogue.py)


class SpecError(Exception):
    pass


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load(path, data=True):
    """The spec with its defaults, validated. data=False (v1.3.0, D6 and A5): the data files and a profile file given by
    its path are not required, for a command that reads no data (the check of a text, hub/check_report.py)."""
    with open(path, encoding="utf-8") as f:
        spec = yaml.safe_load(f)
    spec = with_defaults(spec)
    validate(spec, os.path.dirname(os.path.abspath(path)), data=data)
    return spec


def design(spec):
    """V25 (v1.5.0): the design of the spec, two_level where it gives none."""
    return (spec or {}).get("design") or "two_level"


def one_grouping(spec):
    """V25: True for the designs with one grouping, the areas alone or the strata alone."""
    return design(spec) in ("areas", "strata")


def internal_area(spec):
    """V25: True where the area of the spec is the internal area of design strata."""
    return bool(isinstance(spec.get("area"), dict) and spec["area"].get("internal"))


def with_defaults(spec):
    s = copy.deepcopy(spec)
    s.setdefault("design", "two_level")                         # V25 (v1.5.0): a spec without it, the design of v1.4.0
    if s["design"] == "areas" and "sociodemographic" not in s:
        s["sociodemographic"] = []                              # each area one cell of the engine (D2)
    if s["design"] == "strata" and "area" not in s:
        s["area"] = copy.deepcopy(INTERNAL_AREA)                # the single area of the strata, never written (D2)
    st = copy.deepcopy(DEFAULT_SETTINGS)
    for k, v in (s.get("settings") or {}).items():
        if isinstance(v, dict) and isinstance(st.get(k), dict):
            st[k].update(v)
        else:
            st[k] = v
    s["settings"] = st
    m = copy.deepcopy(DEFAULT_MASKING)
    if s["design"] in DESIGN_MASKING:
        m["sensitivity"] = list(DESIGN_MASKING[s["design"]])   # V25, D4: the handlings that apply in the design
    m.update(s.get("masking") or {})
    s["masking"] = m
    s["sensitivity_extra"] = s.get("sensitivity_extra") or []
    s["weights"] = s.get("weights") or []
    s.setdefault("design_constants", [])
    s["figures"] = s.get("figures") or {}
    s["report"] = s.get("report") or {}
    s["units"] = s.get("units") or {"singular": "individual", "plural": "individuals"}       # both words, or neither
    for o in s.get("outcomes") or []:
        o.setdefault("case_words", {"singular": "case", "plural": "cases"})
    for d in s.get("sociodemographic") or []:
        d.setdefault("label", d.get("name"))
    if isinstance(s.get("period"), dict) and "label" not in s["period"] and "plural" not in s["period"]:
        s["period"].update(label="period", plural="periods")       # V7: neither word given; no plural is formed (V23)
    s.setdefault("toolkit", {})
    s.setdefault("status", "final")                             # V16 (v1.3.0, S1): default final, its source in the log
    s.setdefault("mode", "steps")                               # V24 (v1.4.0, J5): a spec without it, the flow of v1.3.0
    s["rules"] = dict(DEFAULT_RULES, **(s.get("rules") or {})) if isinstance(s.get("rules") or {}, dict) else s.get("rules")
    s.setdefault("rules_applied", [])
    if isinstance(s.get("source"), dict):
        s["source"]["breaks"] = s["source"].get("breaks") or []     # V14
    s["exclude_area_periods"] = s.get("exclude_area_periods") or []   # V15
    return s


def _err(errors, msg):
    errors.append(msg)


TESTED = {"areas": (3, 25), "strata": (2, 12), "outcomes": (1, 2)}   # rendered in the tests (VT, Malmö, S8, synthetic)
TESTED_ONE = {"groups": (4, 36), "outcomes": (1, 3)}   # V25 (v1.5.0): one grouping, rendered and measured in the tests
                                                        # (tests/golden/pdf/, tests/synthetic/make_one.py, tests/matrix/)


def scope_warnings(spec):
    """V5. Warnings, not stops, for a spec whose numbers of areas, sociodemographic strata or outcomes lie outside the
    ranges whose layout the tests have rendered. Each names the question for the user."""
    n_sd = 1
    for d in spec["sociodemographic"]:
        n_sd *= len(d["categories"])
    have = {"areas": len(spec["area"]["categories"]), "strata": n_sd, "outcomes": len(spec["outcomes"])}
    tested = TESTED
    if one_grouping(spec):                                          # V25: the groups of the one grouping
        have = {"groups": have["areas"] if design(spec) == "areas" else n_sd, "outcomes": have["outcomes"]}
        tested = TESTED_ONE
    out = []
    for k, (lo, hi) in tested.items():
        if not lo <= have[k] <= hi and tested is TESTED_ONE:
            out.append(f"{have[k]} {k}, outside the tested range {lo} to {hi}: the report sheet (page 1) and Figure 3a have "
                       f"not been checked for layout at this size. Question for the user: how should the sheet and the "
                       f"figures present the groups (all of them, the highest and lowest, one sheet per part of them, or the "
                       f"full report only)? the hub renders all of them; anything else is a request for a later version")
        elif not lo <= have[k] <= hi:
            out.append(f"{have[k]} {k}, outside the tested range {lo} to {hi}: the report sheet (page 1), Figure S2 (one "
                       f"spoke per area) and the heatmaps have not been checked for layout at this size. Question for the "
                       f"user: how should the sheet and the figures present the areas and strata (all of them, the highest "
                       f"and lowest strata and areas, the larger areas, one sheet per group, or the full report only)? "
                       f"the hub renders all of them; anything else is a request for a later version")
    return out


def sv_problems(spec):
    """V11 (v1.1.0, item 6): with report_language sv, the Swedish words that the report sheet writes, each a non-empty
    text in the sv block beside its English word (hub/sv.py). Returns the fields that are missing."""
    miss = []

    def need(node, keys, where):
        sv = (node or {}).get("sv") if isinstance(node, dict) else None
        for k in keys:
            if not (isinstance(sv, dict) and isinstance(sv.get(k), str) and sv[k].strip()):
                miss.append(f"{where}.sv.{k}")
    need(spec.get("units"), ("singular", "plural"), "units")
    for i, o in enumerate(spec.get("outcomes") or []):
        need(o, ("label",), f"outcomes[{o.get('alias', i)}]")
        need(o.get("case_words"), ("singular", "plural"), f"outcomes[{o.get('alias', i)}].case_words")
    if not internal_area(spec):                                             # V25: the internal area is never written
        need(spec.get("area"), ("label", "plural"), "area")
    if (spec.get("area") or {}).get("group"):
        need(spec["area"]["group"], ("label",), "area.group")
    for c in ([] if internal_area(spec) else (spec.get("area") or {}).get("categories") or []):
        sv = c.get("sv")
        if sv is not None and not (isinstance(sv, dict) and isinstance(sv.get("name"), str) and sv["name"].strip()):
            miss.append(f"area.categories[{c.get('label')}].sv.name")
    for d in spec.get("sociodemographic") or []:
        need(d, ("label",), f"sociodemographic[{d.get('name')}]")
        for c in d.get("categories") or []:
            need(c, ("display", "text"), f"sociodemographic[{d.get('name')}].categories[{c.get('label')}]")
    need(spec.get("period"), ("label", "plural"), "period")
    rep = spec.get("report") or {}
    need(rep, [k for k in ("title", "case_definition", "data_note") if rep.get(k)], "report")
    if (spec.get("source") or {}).get("sv") is not None:                    # optional: the Swedish name of the dataset
        need(spec["source"], ("dataset",), "source")
    return miss


def outside_grid_problems(o, at_lock=False):
    """V13 (v1.2.0, item 4; Johan, STOP A of 2026-11-24): outcomes[].outside_grid, optional, declares units in the
    published totals that belong to no stratum (a category of a sociodemographic dimension outside the published ones):
    meaning and source, each in words, and n and cases, the totals of the analysed periods, which the draft of stage 1
    gives and the locking requires. The build derives them where no cell of the area-period is masked and checks them
    (hub/build_strata.py B18). Returns the problems, each naming the field."""
    og = o.get("outside_grid")
    if og is None:
        return []
    pre = f"outcome {o.get('alias')}: outside_grid"
    if not isinstance(og, dict):
        return [f"{pre} must be a mapping with meaning, source, n and cases"]
    e = []
    extra = sorted(set(og) - {"meaning", "source", "n", "cases"})
    if extra:
        e.append(f"{pre}: unknown field(s) {extra}; the fields are meaning, source, n and cases")
    for k, what in (("meaning", "what the units outside the stratum grid are, in a sentence"),
                    ("source", "where that comes from, in words")):
        if not (isinstance(og.get(k), str) and og[k].strip()):
            e.append(f"{pre}.{k} must say {what}")
    isint = lambda x: isinstance(x, int) and not isinstance(x, bool)
    if "n" in og and not (isint(og["n"]) and og["n"] >= 1):
        e.append(f"{pre}.n must be the number of units outside the stratum grid, from 1")
    if "cases" in og and not (isint(og["cases"]) and 0 <= og["cases"] <= (og["n"] if isint(og.get("n")) else og["cases"])):
        e.append(f"{pre}.cases must be the number of cases among them, from 0 to n")
    if at_lock and not ("n" in og and "cases" in og):
        e.append(f"{pre}: n and cases are required when the specification is locked. Question for the user: take them "
                 f"from the draft of stage 1 (<ID>_spec_draft.yaml), as the checksums, and check them against the data report")
    return e


STATUSES = ("preliminary", "final")                                                          # V16
RELEASE_RE = re.compile(r"^v\d+\.\d+\.\d+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")


def _text(x):
    return isinstance(x, str) and x.strip() != ""


def area_of(spec, a):
    """The area category of the spec named by its label, its code or its short name, or None."""
    for c in spec["area"].get("categories", []):
        if str(a) in (str(c.get("label")), str(c.get("code")), str(c.get("short"))):
            return c
    return None


def record_problems(spec):
    """V14 to V17 (v1.3.0): source.breaks, exclude_area_periods, status and rerun_of. Returns the problems, each
    naming the field."""
    e = []
    periods = [str(p) for p in spec["period"].get("periods") or []]
    sv = spec.get("report_language") == "sv"
    for i, b in enumerate(spec["source"].get("breaks") or []):
        pre = f"source.breaks[{i}]"
        if not isinstance(b, dict):
            e.append(f"{pre} must be a mapping with areas, first_period, event and source"); continue
        extra = sorted(set(b) - {"areas", "first_period", "event", "source", "sv"})
        if extra:
            e.append(f"{pre}: unknown field(s) {extra}; the fields are areas, first_period, event, source and sv")
        ar = b.get("areas", "all")
        if ar != "all":
            if not isinstance(ar, list) or not ar:
                e.append(f"{pre}.areas must be all or a list of areas of the specification")
            else:
                bad = [a for a in ar if area_of(spec, a) is None]
                if bad:
                    e.append(f"{pre}.areas: {bad} not areas of the specification (area.categories, label, code or short)")
        if str(b.get("first_period")) not in periods:
            e.append(f"{pre}.first_period {b.get('first_period')!r} is not a period of the specification "
                     f"(period.periods). Question for the user: does the break fall within the periods of the analysis?")
        for k_, what in (("event", "what happened, in a sentence"), ("source", "where that comes from, in words")):
            if not _text(b.get(k_)):
                e.append(f"{pre}.{k_} must say {what}")
        if sv and not _text((b.get("sv") or {}).get("event")):
            e.append(f"{pre}.sv.event: the Swedish words of the event are required for a Swedish report sheet")
    seen = set()
    for i, x in enumerate(spec.get("exclude_area_periods") or []):
        pre = f"exclude_area_periods[{i}]"
        if not isinstance(x, dict):
            e.append(f"{pre} must be a mapping with area, period, reason and source"); continue
        extra = sorted(set(x) - {"area", "period", "reason", "source", "sv"})
        if extra:
            e.append(f"{pre}: unknown field(s) {extra}; the fields are area, period, reason, source and sv")
        c = area_of(spec, x.get("area"))
        if c is None:
            e.append(f"{pre}.area {x.get('area')!r} is not an area of the specification (area.categories, label, code or short)")
        whole = str(x.get("period")) == "all"                                                   # v1.4.0, B6
        if not whole and str(x.get("period")) not in periods:
            e.append(f"{pre}.period {x.get('period')!r} is not a period of the specification (period.periods), nor all "
                     f"(the area left out as a whole)")
        for k_, what in (("reason", "why the area-period is left out, in a sentence"),
                         ("source", "where the decision and its ground come from, in words")):
            if not _text(x.get(k_)):
                e.append(f"{pre}.{k_} must say {what}; an area-period is left out only on the user's decision, with a "
                         f"reason and a source")
        if sv and not _text((x.get("sv") or {}).get("reason")):
            e.append(f"{pre}.sv.reason: the Swedish words of the reason are required for a Swedish report sheet")
        for p_ in (periods if whole else [str(x.get("period"))]):
            key = (c["label"] if c else x.get("area"), p_)
            if key in seen:
                e.append(f"{pre}: the area-period {key[0]} {key[1]} is left out twice")
            seen.add(key)
    by_area = {}
    for a_, p_ in seen:
        by_area.setdefault(a_, set()).add(p_)
    whole_areas = sorted(a_ for a_, ps in by_area.items() if periods and set(periods) <= ps)      # v1.4.0, B6
    n_areas = len((spec.get("area") or {}).get("categories") or [])
    for ex in ((spec.get("figures") or {}).get("examples") or []):                             # v1.4.0, B6
        c_ = area_of(spec, ex)
        if c_ is not None and c_["label"] in whole_areas:
            e.append(f"figures.examples: the example area {ex} is left out as a whole (exclude_area_periods). Question for "
                     f"the user: which of the analysed areas should be the examples of Figure 2 and Table 3?")
    if whole_areas and n_areas - len(whole_areas) < 2:
        e.append(f"exclude_area_periods: every period of {', '.join(map(str, whole_areas))} is left out, so that "
                 f"{n_areas - len(whole_areas)} {'area remains' if n_areas - len(whole_areas) == 1 else 'areas remain'}; "
                 f"S-MAIHDA needs at least two areas. Question for the user: which areas should the analysis keep?")
    if spec.get("status") not in STATUSES:
        e.append(f"status {spec.get('status')!r} must be preliminary or final. Question for the user: is the analysis "
                 f"preliminary or final?")
    r = spec.get("rerun_of")
    if r is not None:
        pre = "rerun_of"
        if not isinstance(r, dict):
            e.append(f"{pre} must be a mapping with spec_sha256, release, delivered, run and changes")
        else:
            extra = sorted(set(r) - {"spec_sha256", "release", "delivered", "run", "changes"})
            if extra:
                e.append(f"{pre}: unknown field(s) {extra}; the fields are spec_sha256, release, delivered, run and changes")
            if not SHA_RE.match(str(r.get("spec_sha256", ""))):
                e.append(f"{pre}.spec_sha256 must be the SHA-256 of the locked specification of the delivery replaced "
                         f"(64 hexadecimal characters)")
            if not RELEASE_RE.match(str(r.get("release", ""))):
                e.append(f"{pre}.release must be the tag of its release, v<x>.<y>.<z>")
            if not DATE_RE.match(str(r.get("delivered", ""))):
                e.append(f"{pre}.delivered must be the date of its delivery, YYYY-MM-DD")
            if not (isinstance(r.get("run"), int) and not isinstance(r.get("run"), bool) and r["run"] >= 1):
                e.append(f"{pre}.run must be the run number of the delivery replaced, 1 for the first delivery")
            if not _text(r.get("changes")):
                e.append(f"{pre}.changes must say what changed since that delivery, in words")
    return e


def left_out(spec):
    """V15 (Q4, A8): the left-out area-periods, {(area label, period): (index, entry)}."""
    out = {}
    for i, x in enumerate(spec.get("exclude_area_periods") or []):
        c = area_of(spec, x.get("area"))
        if c is not None:
            for p_ in ([str(p) for p in spec["period"]["periods"]] if str(x.get("period")) == "all" else [str(x["period"])]):
                out[(c["label"], p_)] = (i, x)                                                  # v1.4.0, B6: all
    return out


def document_problems(spec, base_dir=".", data=True):
    """V19 (v1.4.0, R3): source.documents, the files that describe the data (metadata, the publisher's handbook, the file
    of missing reporting), each {path, description, licence} with an optional sha256 and url. The path must exist (where
    the data are read), and a given SHA-256 must match. Returns the problems."""
    e = []
    docs = (spec.get("source") or {}).get("documents")
    if docs is None:
        return e
    if not isinstance(docs, list):
        return ["source.documents must be a list of the files that describe the data, each with path, description and "
                "licence"]
    for i, d in enumerate(docs):
        pre = f"source.documents[{i}]"
        if not isinstance(d, dict):
            e.append(f"{pre} must be a mapping with path, description and licence"); continue
        extra = sorted(set(d) - {"path", "description", "licence", "sha256", "url"})
        if extra:
            e.append(f"{pre}: unknown field(s) {extra}; the fields are path, description, licence, sha256 and url")
        for k_, what in (("path", "the path of the file, from the folder of the specification"),
                         ("description", "what the file is, in words"),
                         ("licence", "the licence of the file, which decides whether the package may hold it")):
            if not _text(d.get(k_)):
                e.append(f"{pre}.{k_} must give {what}")
        if data and _text(d.get("path")):
            p = d["path"] if os.path.isabs(d["path"]) else os.path.join(base_dir, d["path"])
            if not os.path.exists(p):
                e.append(f"{pre}: file not found: {d['path']}")
            elif d.get("sha256") and sha256_file(p) != d["sha256"]:
                e.append(f"{pre} {d['path']}: SHA-256 differs from the spec")
    return e


PDF_TABLE_KEYS = ("pdf", "sha256", "profile", "record", "doi", "page", "table")


def pdf_table_problems(spec, base_dir=".", data=True):
    """V26 (v1.5.0, task item d): source.pdf_table, the published table that the data file was read from. Returns the
    problems."""
    t = (spec.get("source") or {}).get("pdf_table")
    if t is None:
        return []
    if not isinstance(t, dict):
        return ["source.pdf_table must be a mapping with pdf, profile, record, doi, page and table"]
    e = [f"source.pdf_table.{k} missing" for k in PDF_TABLE_KEYS if k not in t]
    extra = sorted(set(t) - set(PDF_TABLE_KEYS))
    if extra:
        e.append(f"source.pdf_table: unknown field(s) {extra}; the fields are {', '.join(PDF_TABLE_KEYS)}")
    if e or not data:
        return e
    from hub import pdf_table as PT
    path = lambda x: x if os.path.isabs(x) else os.path.join(base_dir, x)
    try:                                                                                  # v1.6.0, 4.4 (D11)
        prof_path = PT.resolve_profile(t["profile"], base_dir)
    except PT.PdfTableError as x:
        return [f"source.pdf_table.profile: {x}"]
    for k, fp in (("pdf", path(t["pdf"])), ("profile", prof_path), ("record", path(t["record"]))):
        if not os.path.exists(fp):
            e.append(f"source.pdf_table.{k}: file not found: {t[k]}")
    if e:
        return e
    if sha256_file(path(t["pdf"])) != t["sha256"]:
        e.append(f"source.pdf_table.pdf {t['pdf']}: SHA-256 differs from the spec")
    with open(prof_path, encoding="utf-8") as f:
        prof = yaml.safe_load(f) or {}
    if prof.get("pdf_sha256") and prof["pdf_sha256"] != t["sha256"]:                     # v1.6.0, 4.4 (D11)
        e.append(f"source.pdf_table.sha256 differs from the pdf_sha256 of the table profile {t['profile']}, which was made "
                 f"for another PDF. Question for the user: is this the publication, and the version of it, that the "
                 f"request names?")
    for k in ("doi", "page", "table"):
        if str(prof.get(k)) != str(t.get(k)):
            e.append(f"source.pdf_table.{k} {t.get(k)!r} differs from the table profile ({prof.get(k)!r}). Question for "
                     f"the user: the DOI, the page of the PDF file and the number of the table, as the request gives them")
    want = {"areas": "areas", "strata": "strata"}.get(design(spec))
    if prof.get("grouping") and want != prof.get("grouping"):
        e.append(f"source.pdf_table: the table profile reads grouping {prof.get('grouping')!r}, and the design is "
                 f"{design(spec)}. Question for the user: which design does the table give?")
    return e


def unreported_expected(spec):
    """V20 (v1.4.0, R3): the area-periods that the source says are not reported (source.unreported_expected, for example
    from the publisher's file of missing reporting), as {(area label, period)} within the periods of the analysis, or None
    where the specification gives no list."""
    ue = (spec.get("source") or {}).get("unreported_expected")
    if ue is None:
        return None
    periods = [str(p) for p in spec["period"]["periods"]]
    out = set()
    for x in ue:
        c = area_of(spec, x.get("area"))
        ps = x.get("periods", [])
        for p_ in (periods if ps == "all" else [str(y) for y in (ps if isinstance(ps, list) else [ps])]):
            if c is not None and p_ in periods:
                out.add((c["label"], p_))
    return out


def unreported_expected_problems(spec):
    """V20 (v1.4.0, R3): each entry of source.unreported_expected is {area, periods, source}: an area of the spec, a list
    of its periods (or all), and the source in words. Returns the problems."""
    e = []
    ue = (spec.get("source") or {}).get("unreported_expected")
    if ue is None:
        return e
    if not isinstance(ue, list):
        return ["source.unreported_expected must be a list of {area, periods, source}, from the file of missing reporting"]
    periods = [str(p) for p in spec["period"]["periods"]]
    for i, x in enumerate(ue):
        pre = f"source.unreported_expected[{i}]"
        if not isinstance(x, dict):
            e.append(f"{pre} must be a mapping with area, periods and source"); continue
        extra = sorted(set(x) - {"area", "periods", "source"})
        if extra:
            e.append(f"{pre}: unknown field(s) {extra}; the fields are area, periods and source")
        if area_of(spec, x.get("area")) is None:
            e.append(f"{pre}.area {x.get('area')!r} is not an area of the specification (area.categories, label, code or short)")
        ps = x.get("periods")
        if ps != "all":
            bad = [p for p in (ps if isinstance(ps, list) else [ps]) if str(p) not in periods]
            if bad or not ps:
                e.append(f"{pre}.periods must be a list of periods of the specification (period.periods), or all; "
                         f"{bad or 'none given'}")
        if not _text(x.get("source")):
            e.append(f"{pre}.source must say where the list comes from (the file of missing reporting), in words")
    return e


NAIVE_PLURAL = re.compile(r"(?:[^aeiou\W\d_]y|s|x|z|ch|sh)$", re.IGNORECASE)


def plural_problems(spec):
    """V23 (v1.4.0, after the review of STOP B): each English word of the reports with its plural given, and no plural
    that is the singular with an s where the singular ends in a consonant and y, or in s, x, z, ch or sh; no digit in
    the words of the unit, the area and the period, in English or Swedish (a number word in them is refused by C1,
    since quoted_texts() holds them). Returns the problems, each with its question."""
    e = []
    pairs = [("units", spec.get("units") or {}, "singular"), ("area", spec.get("area") or {}, "label"),
             ("period", spec.get("period") or {}, "label")]
    pairs += [(f"outcomes[{o.get('alias', i)}].case_words", o.get("case_words") or {}, "singular")
              for i, o in enumerate(spec.get("outcomes") or [])]
    for where, node, sg_key in pairs:
        if not isinstance(node, dict):
            continue
        sg, pl = node.get(sg_key), node.get("plural")
        if not _text(sg):
            if _text(pl):
                e.append(f"{where}.{sg_key} missing beside {where}.plural {pl!r}. Question for the user: the singular of "
                         f"{pl!r}?")
            continue
        if not _text(pl):
            e.append(f"{where}.plural missing: the hub forms no plural. Question for the user: the plural of {sg!r}?")
        elif str(pl).strip() == str(sg).strip() + "s" and NAIVE_PLURAL.search(str(sg).strip()):
            e.append(f"{where}.plural {pl!r} is {sg!r} with an s, which is not the English plural of a word ending as "
                     f"{sg!r} does. Question for the user: the plural of {sg!r}?")
    for blk, keys in (("units", ("singular", "plural")), ("area", ("label", "plural")), ("period", ("label", "plural"))):
        node = spec.get(blk) or {}
        if not isinstance(node, dict):
            continue
        for path, x in [(f"{blk}.{k}", node.get(k)) for k in keys] + \
                       [(f"{blk}.sv.{k}", (node.get("sv") or {}).get(k)) for k in keys]:
            if _text(x) and re.search(r"\d", str(x)):
                e.append(f"{path} {x!r} holds a number: the words of the unit, the area and the period are written into "
                         f"every count of the reports. Question for the user: the word alone, as in {blk}?")
    return e


def mode_problems(spec):
    """V24 (v1.4.0, J5): mode (exceptions or steps), rules (the default rule for each case that only the data show: stop,
    or minn_1 and declare) and rules_applied (each {rule, case}: a rule that the analysis chat applied, with the case in
    words; only a rule that the request chose, not stop). Returns the problems."""
    e = []
    if spec.get("mode") not in MODES:
        e.append(f"mode {spec.get('mode')!r} must be exceptions or steps. Question for the user: should the analysis stop "
                 f"at exceptions only, or at each step?")
    rules = spec.get("rules")
    if not isinstance(rules, dict):
        return e + ["rules must be a mapping of each case that only the data show to its rule"]
    for k_, v_ in rules.items():
        if k_ not in RULES:
            e.append(f"rules.{k_}: not a rule of the hub; the rules are {', '.join(RULES)}")
        elif v_ not in RULES[k_]:
            e.append(f"rules.{k_} {v_!r} must be {' or '.join(RULES[k_])}")
    ra = spec.get("rules_applied")
    if not isinstance(ra, list):
        return e + ["rules_applied must be a list of {rule, case}"]
    for i, x in enumerate(ra):
        pre = f"rules_applied[{i}]"
        if not isinstance(x, dict) or set(x) - {"rule", "case"}:
            e.append(f"{pre} must be a mapping with rule and case"); continue
        if x.get("rule") not in RULES:
            e.append(f"{pre}.rule {x.get('rule')!r} is not a rule of the hub")
        elif rules.get(x["rule"]) == "stop":
            e.append(f"{pre}: the rule {x['rule']} is stop in the request (rules.{x['rule']}); a rule is applied only "
                     f"where the request chose it")
        if not _text(x.get("case")):
            e.append(f"{pre}.case must say the case that the data showed, in words")
    applied = {x.get("rule") for x in ra if isinstance(x, dict)}
    if applied and spec.get("mode") != "exceptions":
        e.append("rules_applied: a rule of the request is applied only in mode exceptions; in mode steps the user decides "
                 "each case at the STOP of stage 1")
    if "no_stratum_reaches_minn" in applied and (spec.get("settings") or {}).get("minn") != 1:
        e.append("rules_applied: the rule no_stratum_reaches_minn sets settings.minn to 1, and settings.minn is "
                 f"{(spec.get('settings') or {}).get('minn')!r}")
    if "outside_grid" in applied and not any(o.get("outside_grid") for o in spec.get("outcomes") or []):
        e.append("rules_applied: the rule outside_grid declares the units outside the stratum grid in "
                 "outcomes[].outside_grid, and no outcome declares them")
    return e


def unit_is_person(spec):
    """V22 (v1.4.0, W2): whether the unit of the counts is a person (units.person, default true). With false, the full
    report and the report sheets say in one sentence that the counts are of the unit, not of persons."""
    return (spec.get("units") or {}).get("person", True) is not False


def left_out_areas(spec):
    """B6 (v1.4.0, the known defect of v1.3.0): the labels of the areas left out as a whole, every period of the analysis
    left out (an entry with period all, or one entry for each period), in the order of the spec. They leave the stratum
    tables and the engine; the reports name them with their reason and source."""
    lo = left_out(spec)
    periods = [str(p) for p in spec["period"]["periods"]]
    return [c["label"] for c in spec["area"]["categories"] if all((c["label"], p) in lo for p in periods)]


def break_areas(spec, b):
    """V14: the area labels of a break (every area for all)."""
    if b.get("areas", "all") == "all":
        return [c["label"] for c in spec["area"]["categories"]]
    return [area_of(spec, a)["label"] for a in b["areas"]]


def run_number(spec):
    """V17: the run number of this analysis, 1 without rerun_of."""
    r = spec.get("rerun_of")
    return r["run"] + 1 if isinstance(r, dict) and isinstance(r.get("run"), int) else 1


def package_stem(spec):
    """V17 (S2, answer 7 of STOP A): the name of the package, <ID>_package, or <ID>_r<n>_package for a rerun."""
    n = run_number(spec)
    return f"{spec['id']}_package" if n == 1 else f"{spec['id']}_r{n}_package"


def quoted_texts(spec, lang=None):
    """V18 (v1.3.0, D4 and C1): every text of the spec that a report may write, as (path, text, language). The full
    report writes purpose, source.dataset, .url, .legal_status and .licence (Analysis summary), the outcome label and
    direction, outside_grid.meaning and .source and the benchmark source (Data and strata, hub/report_full.py; named
    here from v1.6.0, task item 1.2), report.* and the breaks and left-out area-periods;
    the report sheets the outcome label, the case words, the dataset, report.* and the short breaks and left-out
    area-periods; the tables and figures the outcome label; the data report and the analysis log the outside_grid
    texts, the benchmark source and wording, the breaks and the left-out area-periods. v1.4.0, after the review of
    STOP B: also the words of the unit, the area, the group of areas and the period, in English and Swedish, which
    every report writes; the category labels of the dimensions stay outside, since they hold numbers by design (age
    groups). lang: en, sv or None (both)."""
    out = []

    def add(path, t, lg):
        if _text(t) and (lang is None or lang == lg):
            out.append((path, str(t), lg))
    src = spec.get("source") or {}
    add("purpose", spec.get("purpose"), "en")
    for blk, keys in (("units", ("singular", "plural")), ("area", ("label", "plural")),     # v1.4.0, review of STOP B
                      ("period", ("label", "plural"))):
        node = spec.get(blk) or {}
        if isinstance(node, dict):
            for k_ in keys:
                add(f"{blk}.{k_}", node.get(k_), "en")
                add(f"{blk}.sv.{k_}", (node.get("sv") or {}).get(k_), "sv")
    grp = (spec.get("area") or {}).get("group") if isinstance(spec.get("area"), dict) else None
    if isinstance(grp, dict):
        add("area.group.label", grp.get("label"), "en")
        add("area.group.sv.label", (grp.get("sv") or {}).get("label"), "sv")
    for k_ in ("dataset", "url", "legal_status", "licence"):
        add(f"source.{k_}", src.get(k_), "en")
    add("source.sv.dataset", (src.get("sv") or {}).get("dataset"), "sv")
    for i, o in enumerate(spec.get("outcomes") or []):
        pre = f"outcomes[{o.get('alias', i)}]"
        add(f"{pre}.label", o.get("label"), "en")
        add(f"{pre}.direction", o.get("direction"), "en")
        add(f"{pre}.denominator_definition", o.get("denominator_definition"), "en")     # V29 (v1.6.0)
        for n_ in ("singular", "plural"):
            add(f"{pre}.case_words.{n_}", (o.get("case_words") or {}).get(n_), "en")
            add(f"{pre}.case_words.sv.{n_}", ((o.get("case_words") or {}).get("sv") or {}).get(n_), "sv")
        add(f"{pre}.sv.label", (o.get("sv") or {}).get("label"), "sv")
        og = o.get("outside_grid") or {}
        add(f"{pre}.outside_grid.meaning", og.get("meaning"), "en")
        add(f"{pre}.outside_grid.source", og.get("source"), "en")
        bm = o.get("benchmark") or {}
        add(f"{pre}.benchmark.source", bm.get("source"), "en")
        add(f"{pre}.benchmark.published.wording", (bm.get("published") or {}).get("wording"), "en")
    rep = spec.get("report") or {}
    for k_ in ("title", "case_definition", "data_note"):
        add(f"report.{k_}", rep.get(k_), "en")
        add(f"report.sv.{k_}", (rep.get("sv") or {}).get(k_), "sv")
    for i, b in enumerate(src.get("breaks") or []):
        if isinstance(b, dict):
            add(f"source.breaks[{i}].event", b.get("event"), "en")
            add(f"source.breaks[{i}].source", b.get("source"), "en")
            add(f"source.breaks[{i}].sv.event", (b.get("sv") or {}).get("event"), "sv")
    for i, x in enumerate(spec.get("exclude_area_periods") or []):
        if isinstance(x, dict):
            add(f"exclude_area_periods[{i}].reason", x.get("reason"), "en")
            add(f"exclude_area_periods[{i}].source", x.get("source"), "en")
            add(f"exclude_area_periods[{i}].sv.reason", (x.get("sv") or {}).get("reason"), "sv")
    if isinstance(spec.get("rerun_of"), dict):
        add("rerun_of.changes", spec["rerun_of"].get("changes"), "en")
    for i, x in enumerate(spec.get("rules_applied") or []):                         # v1.4.0, J5: the full report writes it
        if isinstance(x, dict):
            add(f"rules_applied[{i}].case", x.get("case"), "en")
    return out


WORD_PATHS = re.compile(r"^(?:units\.|area\.(?:label|plural|sv\.|group\.)|period\.)")
# V18 (v1.6.0, D21): the quoted texts that cite a published title or source, which the terms of one grouping set aside
CITATION_PATHS = re.compile(r"^(?:source\.(?:sv\.)?dataset|source\.breaks\[\d+\]\.source|exclude_area_periods\[\d+\]"
                            r"\.source|outcomes\[[^\]]*\]\.(?:benchmark|outside_grid)\.source)$")


def quoted_spans(spec):
    """D4: the quoted texts as spans, whitespace collapsed, longest first, which the number checks set aside so that a
    digit inside a text of the user is accepted there. The words of the unit, the area, the group and the period are
    left out (v1.4.0, review of STOP B): they hold no digit (V23), and the number checks read them beside the numbers
    ("fewer than 30 individuals")."""
    return sorted({re.sub(r"\s+", " ", t).strip() for p, t, _ in quoted_texts(spec) if not WORD_PATHS.match(p)},
                  key=len, reverse=True)


def full_stop(t):
    """v1.6.0 (task item 1.3; D19 and F1 of the plan): the full stop that a report writes after a quoted text inside a
    sentence, "" where the text ends with its own (hub/report_full.py, hub/build_strata.py; C35)."""
    return "" if str(t).rstrip().endswith((".", "!", "?")) else "."


def source_verb(spec, lang="en"):
    """v1.6.0 (task item 2.3; comment 1 of #9, D6): the word of the date of the source, "downloaded" ("hämtad") for a
    table read from a published PDF (source.pdf_table), "extracted" ("uttag") for every other source. The Swedish words
    are PHRASES got_pdf and got_extract of hub/sv.py, so that they belong to the closed vocabulary of the sheet."""
    pdf = bool(((spec or {}).get("source") or {}).get("pdf_table"))
    if lang == "sv":
        from hub import sv as svmod
        return svmod.PHRASES["got_pdf" if pdf else "got_extract"]
    return ("extracted", "downloaded")[pdf]


def citation_spans(spec):
    """V18 (v1.6.0, D21): the quoted texts of CITATION_PATHS, whitespace collapsed, longest first, which C32
    (hub/check_report.py check_one_grouping()) removes from a report before it looks for the terms of one grouping."""
    return sorted({re.sub(r"\s+", " ", t).strip() for p, t, _ in quoted_texts(spec) if CITATION_PATHS.match(p)},
                  key=len, reverse=True)


def period_problems(spec):
    """V28 (v1.6.0, task item 1.1; D3): each period of period.periods written with letters, digits, the hyphen, the en
    dash and the underscore only. Returns the problems, each with its question; refused at locking, warned by stage1."""
    bad = [str(p) for p in (spec.get("period") or {}).get("periods") or [] if not PERIOD_RE.match(str(p))]
    return [f"period.periods: the period {p!r} holds a character other than a letter, a digit, a hyphen, an en dash or "
            f"an underscore, which the keys of Table A cannot name. Question for the user: the period written with "
            f"letters, digits, a hyphen, an en dash or an underscore (for example 2011–2013 or 2025-07)?" for p in bad]


def text_problems(spec):
    """C1 (v1.3.0): each quoted text through the style checks of the reports (hub/check_report.py text_style()).
    V18 (v1.6.0, task item 1.2): in a design with one grouping, also through the terms of C32 (one_grouping_terms()),
    the citations of CITATION_PATHS aside; and in every design through C34, a text in braces that is not a temporary
    citation (tests/unit/test_text_rules.py holds each rule of the reports against the locking). Returns the problems, each naming the field and the word."""
    from hub import check_report
    e = []
    terms = {lg: check_report.one_grouping_terms(spec, lg) for lg in ("en", "sv")} if one_grouping(spec) else {}
    for path, t, lg in quoted_texts(spec):
        if path == "source.url":
            continue
        for what, word in check_report.text_style(t, spec, lg):
            e.append(f"{path}: {what} {word!r}. The reports quote this text word for word and refuse it there; rewrite it "
                     f"(docs/reporting_rules.md)")
        for x in check_report.unrendered(str(t)):                                               # C34 (v1.6.0)
            e.append(f"{path}: a text in braces {x!r}, which the reports write as it stands and C34 refuses (only a "
                     f"temporary citation {{Author, Year}} is set aside); rewrite it without the braces")
        if terms and not CITATION_PATHS.match(path):                                             # D21 (v1.6.0)
            flat = re.sub(r"\s+", " ", str(t))
            for pat in terms[lg]:
                m = re.search(pat, flat)
                if m:
                    e.append(f"{path}: a word about the level held at one value or about Questions 2 and 4 in design "
                             f"{design(spec)}, {m.group(0)!r}. The reports quote this text word for word, and C32 refuses "
                             f"it there. Question for the user: the text rewritten without it (the reports answer "
                             f"Questions 2 and 4 with \"Not applicable\" in this design)?")
    return e


def design_problems(spec):
    """V25 (v1.5.0, task item a; D1 and D4 of the plan): the fields that a design refuses, each with its question.
    The spec has its defaults (with_defaults())."""
    d, e = design(spec), []
    if d not in DESIGNS:
        return [f"design {d!r}: the designs are two_level (areas crossed with sociodemographic strata), areas (the areas "
                f"alone) and strata (the sociodemographic strata alone). Question for the user: which design?"]
    dims = spec.get("sociodemographic") or []
    allowed = set(DESIGN_MASKING[d])
    bad = [h for h in (spec.get("masking") or {}).get("sensitivity") or [] if h in MASKING_HANDLINGS and h not in allowed]
    if bad:
        why = {"areas": "a masked area row is the total of its area, so no published margin gives the masked count (H2 to "
                        "H4), and H5 is the main analysis",
               "strata": "the masked cell is the national stratum cell, so the allocation has no seed (H2 to H4), and H6 "
                         "would leave out the only area"}.get(d, "")
        e.append(f"masking.sensitivity {bad}: not applicable in design {d} ({why}). Question for the user: the sensitivity "
                 f"analyses of masked cells that apply, {sorted(allowed)}?")
    if d == "two_level" and not dims:
        e.append("sociodemographic: no dimension in design two_level. Question for the user: the dimensions of the strata, "
                 "or design: areas for the areas alone?")
    if d == "areas":
        q = ("Question for the user: design two_level, if the source publishes the strata by area, or the analysis of the "
             "areas without this field?")
        if dims:
            e.append(f"sociodemographic: {len(dims)} dimension(s) in design areas, which has none. {q}")
        for path, val in (("twin_dimension", spec.get("twin_dimension")),
                          ("figures.category_order", (spec.get("figures") or {}).get("category_order")),
                          ("figures.examples", (spec.get("figures") or {}).get("examples")),
                          ("figures.colour_group", (spec.get("figures") or {}).get("colour_group")),
                          ("area.group", (spec.get("area") or {}).get("group"))):
            if val:
                e.append(f"{path}: not applicable in design areas, which has no strata within the areas. {q}")
        for o in spec.get("outcomes") or []:
            if o.get("outside_grid"):
                e.append(f"outcomes[{o.get('alias')}].outside_grid: no unit stands outside a grid of strata in design "
                         f"areas, which has none. {q}")
        if (spec.get("rules") or {}).get("outside_grid") not in (None, "stop"):
            e.append(f"rules.outside_grid {spec['rules']['outside_grid']!r}: no unit stands outside a grid of strata in "
                     f"design areas; the rule is stop. {q}")
    if d == "strata":
        q = ("Question for the user: design two_level, if the source publishes the strata by area, or the analysis of the "
             "strata without this field?")
        if not internal_area(spec):
            given = sorted(f"area.{k}" for k in (spec.get("area") or {}))
            e.append(f"area: design strata has no area, and the specification gives {', '.join(given) or 'area'}. {q}")
        if not dims:
            e.append("sociodemographic: no dimension in design strata. Question for the user: the dimensions of the strata?")
        else:
            n = 1
            for x in dims:
                n *= len(x.get("categories") or [])
            if n < 2:
                e.append(f"sociodemographic: {n} stratum in design strata; S-MAIHDA needs at least two groups. Question for "
                         f"the user: the dimensions and categories of the strata?")
        if spec.get("exclude_area_periods"):
            e.append(f"exclude_area_periods: design strata has no area to leave out. {q}")
        # the review of STOP B of v1.5.0, F2: fields that change no output in design strata
        if spec.get("twin_dimension") is not None:
            e.append(f"twin_dimension: not applicable in design strata, which has no modification by area and forms no "
                     f"pair of strata. {q}")
        if (spec.get("figures") or {}).get("category_order"):
            e.append(f"figures.category_order: not applicable in design strata, whose figures and report sheet order the "
                     f"strata by their share. {q}")
        for path in ("examples", "colour_group"):
            if (spec.get("figures") or {}).get(path):
                e.append(f"figures.{path}: the areas of the figures do not exist in design strata. {q}")
        if (spec.get("source") or {}).get("unreported_expected"):
            e.append(f"source.unreported_expected: design strata has no area-periods. {q}")
        for i, b in enumerate((spec.get("source") or {}).get("breaks") or []):
            if b.get("areas") != "all":
                e.append(f"source.breaks[{i}].areas {b.get('areas')!r}: design strata has no area; a break applies to all. {q}")
    return e


def validate(spec, base_dir=".", data=True):
    e = []
    for k in REQUIRED:
        if k not in spec:
            _err(e, f"missing field: {k}")
    if e:
        raise SpecError("; ".join(e))
    if not ID_RE.match(str(spec["id"])):
        _err(e, f"id {spec['id']!r} is not <SOURCE>-<YYYYMMDD>-<short name>")
    if spec["level"] not in ("standard", "publication"):
        _err(e, "level must be standard or publication")
    if spec["report_language"] not in LANGUAGES:                                             # V1, scope A; V11
        _err(e, f"report_language {spec['report_language']!r}: the hub writes the full report in English and the report "
                "sheet in English (en) or Swedish (sv). Question for the user: the language of the report sheet, English or "
                "Swedish? Reports in another language are a request for a later version")
    if spec["report_language"] == "sv":                                                      # V11
        miss = sv_problems(spec)
        if miss:
            _err(e, f"report_language sv: the Swedish words of the report sheet are missing: {', '.join(miss)}. Question "
                    "for the user: the words of the report sheet in Swedish (request, section 4), each in the sv block "
                    "beside its English word")
    src = spec["source"]
    for k in ("profile", "dataset", "extract_date", "legal_status", "licence", "files"):
        if k not in src:
            _err(e, f"source.{k} missing")
    if "profile" in src and (data or not profmod.is_path(src["profile"])):                 # V12; D6, A5
        try:
            profmod.load(src["profile"], base_dir)
        except profmod.ProfileError as ex:
            _err(e, str(ex))
    for f in (src.get("files", []) if data else []):                                         # D6
        p = f["path"] if os.path.isabs(f["path"]) else os.path.join(base_dir, f["path"])
        if not os.path.exists(p):
            _err(e, f"source file not found: {f['path']}")
        elif f.get("sha256") and sha256_file(p) != f["sha256"]:
            _err(e, f"source file {f['path']}: SHA-256 differs from the spec")
    for x in pdf_table_problems(spec, base_dir, data):                                      # v1.5.0, V26
        _err(e, x)
    for x in document_problems(spec, base_dir, data) + unreported_expected_problems(spec):     # v1.4.0, R3 (V19, V20)
        _err(e, x)
    for x in plural_problems(spec):                                                         # v1.4.0, V23
        _err(e, x)
    for x in mode_problems(spec):                                                           # v1.4.0, J5 (V24)
        _err(e, x)
    up = (spec.get("units") or {}).get("person")                                            # v1.4.0, W2 (V22)
    if up is not None and not isinstance(up, bool):
        _err(e, f"units.person {up!r} must be true or false. Question for the user: is the unit of the counts a person "
                f"(a patient, a respondent), or something else (a contact, a visit, a prescription)?")
    aliases = [o.get("alias") for o in spec["outcomes"]]
    if len(set(aliases)) != len(aliases):
        _err(e, "outcome aliases are not unique")
    for o in spec["outcomes"]:
        for k in ("alias", "label", "case", "denominator", "direction"):
            if k not in o:
                _err(e, f"outcome {o.get('alias')}: {k} missing")
        if o.get("higher_is_worse") is not True:                                            # V2, scope B
            _err(e, f"outcome {o.get('alias')}: higher_is_worse must be true. The hub classifies high-risk strata and "
                    "words its reports (Rose's prevention paradox, the strata below the overall share) for a share where "
                    "a higher share is worse. Question for the user: is a higher share worse? If not, which unfavourable "
                    "case is analysed instead (as the waiting-time study counts waits over 90 days instead of the "
                    "published share within 90 days)? Where the source publishes only the favourable count, the hub forms "
                    "the unfavourable case as the denominator minus it: outcomes[].case_from: complement (V27)")
        e.extend(case_from_problems(o, spec["source"].get("measures")))                     # V27 (v1.5.0, D15)
        dd = o.get("denominator_definition")                                                   # V29 (v1.6.0, D10)
        if dd is not None and (not isinstance(dd, str) or not dd.strip()):
            e.append(f"outcome {o.get('alias')}: denominator_definition must be a text, the denominator in words as the "
                     f"source defines it. Question for the user: how does the source define the denominator?")
        bm = o.get("benchmark")                                                             # V6
        if bm is not None:
            pre = f"outcome {o.get('alias')}: benchmark"
            isnum = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
            if not isinstance(bm, dict):
                _err(e, f"{pre} must be a mapping with value and source")
            else:
                extra = sorted(set(bm) - {"value", "source", "published"})
                if extra:
                    _err(e, f"{pre}: unknown field(s) {extra}; the fields are value, source and published")
                if not (isnum(bm.get("value")) and 0 <= bm["value"] <= 100):
                    _err(e, f"{pre}.value must be a share from 0 to 100 (percent) of the analysed case, met at or below it")
                if not (isinstance(bm.get("source"), str) and bm["source"].strip()):
                    _err(e, f"{pre}.source must say where the benchmark comes from, in words")
                pub = bm.get("published")
                if pub is not None:
                    if not (isinstance(pub, dict) and isnum(pub.get("value")) and 0 <= pub["value"] <= 100
                            and isinstance(pub.get("wording"), str) and pub["wording"].strip()):
                        _err(e, f"{pre}.published needs value (the share stated for the published direction, 0 to 100) "
                                "and wording (the statement in words)")
                    elif isnum(bm.get("value")) and abs(bm["value"] - (100 - pub["value"])) > 1e-9:
                        _err(e, f"{pre}.value {bm['value']} is not 100 minus published.value {pub['value']}. A benchmark "
                                "stated for the published direction is converted to the analysed case, where a higher share "
                                "is worse (at least 80% completed within 90 days is at most 20% long waits). Question for "
                                "the user: which value applies to the analysed case?")
        e.extend(outside_grid_problems(o))                                                   # V13
        if not ALIAS_RE.match(str(o.get("alias", ""))):
            _err(e, f"outcome alias {o.get('alias')!r} is not 2 to 3 lower-case letters")
        elif o["alias"] in RESERVED_ALIASES:
            _err(e, f"outcome alias {o['alias']!r} is reserved: it begins keys of the catalogue that are not per outcome")
    dp = design_problems(spec)                                                              # V25 (v1.5.0)
    for x in dp:
        _err(e, x)
    if dp and design(spec) not in DESIGNS:
        raise SpecError("; ".join(e))
    a = spec["area"]
    for k in ("variable", "label", "plural", "categories"):
        if k not in a and not internal_area(spec):
            _err(e, f"area.{k} missing")
    if len(a.get("categories", [])) < 2 and not internal_area(spec):                          # V3, scope C
        _err(e, f"area: {len(a.get('categories', []))} categories; S-MAIHDA needs at least two areas. Question for the "
                "user: which area level (region, municipality, care unit or another organisational unit)? For the "
                "sociodemographic strata alone, without areas, the design is design: strata")
    codes = [c.get("code") for c in a.get("categories", [])]
    if None not in codes and len(set(codes)) != len(codes):
        _err(e, "area codes are not unique")
    for d in spec["sociodemographic"]:
        for k in ("variable", "name", "categories"):
            if k not in d:
                _err(e, f"sociodemographic dimension {d.get('name')}: {k} missing")
    if not spec["period"].get("pooled", True):
        _err(e, "period.pooled false is not supported by the hub: the periods are pooled into one analysis. Question for "
                "the user: should the periods be pooled, or analysed one by one (a separate spec per period; an "
                "analysis per period in one spec is a request for a later version)?")
    st = spec["settings"]
    if not (isinstance(st["minn"], int) and st["minn"] > 0):
        _err(e, "settings.minn must be a positive integer")
    if not (isinstance(st["B"], int) and st["B"] > 0):
        _err(e, "settings.B must be a positive integer")
    if st["threshold"] != DEFAULT_SETTINGS["threshold"]:                                    # V10
        _err(e, f"settings.threshold {st['threshold']!r}: the hub classifies a stratum as high risk at or above the crude "
                "overall share, its only threshold. Question for the user: is a stratum high risk at or above the overall "
                "share? Another threshold is a request for a later version")
    an = st["anomaly"]
    if an["rule"] not in ("national_share", "own_median"):
        _err(e, "settings.anomaly.rule must be national_share or own_median")
    if not (0 < an["low"] < 1 < an["high"]):
        _err(e, "settings.anomaly thresholds must satisfy 0 < low < 1 < high")
    sh = st["anomaly_share"]                                                                # v1.4.0, Q1 (V21)
    num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
    if not (isinstance(sh, dict) and set(sh) == {"z", "min_pp"} and num(sh["z"]) and num(sh["min_pp"])
            and sh["z"] > 0 and 0 <= sh["min_pp"] < 100):
        _err(e, "settings.anomaly_share must be {z, min_pp}: the number of standard errors (above 0) and the smallest "
                "difference in percentage points (0 to 100) by which the difference between the share of cases of an "
                "area-period and the national share must depart from its median for the area to be flagged")
    for dc in spec["design_constants"]:
        if "value" not in dc or "meaning" not in dc:
            _err(e, "design_constants entries need value and meaning")
    m = spec["masking"]
    if m.get("primary") != "complete_case":
        _err(e, "masking.primary must be complete_case, the only primary handling of the hub; the handlings H2 to H6 "
                "are run as sensitivity analyses. Question for the user: is complete case acceptable as the primary "
                "handling, with the others as sensitivity analyses?")
    bad = [h for h in m.get("sensitivity") or [] if h not in MASKING_HANDLINGS]
    if bad:
        _err(e, f"masking.sensitivity: unknown handling(s) {bad}; known: {sorted(MASKING_HANDLINGS)}")
    measures = spec["source"].get("measures")
    tags = set()
    for x in spec["sensitivity_extra"]:
        tag = x.get("tag")
        if not (isinstance(tag, str) and TAG_RE.match(tag)) or tag in MASKING_HANDLINGS or tag in tags:
            _err(e, f"sensitivity_extra: tag {tag!r} must be unique, 2 to 6 upper-case letters or digits, and not H2 to H6")
        tags.add(tag)
        if not x.get("label"):
            _err(e, f"sensitivity_extra {tag}: label missing")
        for part in ("case", "denominator"):
            t = x.get(part)
            if not isinstance(t, dict) or not t.get("plus"):
                _err(e, f"sensitivity_extra {tag}: {part} needs plus (a list of measures) and may have minus and floor")
                continue
            unknown = [mm for mm in (t.get("plus") or []) + (t.get("minus") or []) if measures and mm not in measures]
            if unknown:
                _err(e, f"sensitivity_extra {tag}: {part}: measures {unknown} are not in source.measures")
        for al in x.get("outcomes") or []:
            if al not in aliases:
                _err(e, f"sensitivity_extra {tag}: outcome {al!r} is not an outcome alias")
    for w in spec["weights"]:
        if not (isinstance(w.get("prefix"), str) and w["prefix"]) or not w.get("label"):
            _err(e, "weights entries need prefix (the engine's column prefix: <prefix>_sum, _cases, _sq_cases, _sq_noncases) and label")
    for dn, order in (spec["figures"].get("category_order") or {}).items():
        d = next((d for d in spec["sociodemographic"] if d["name"] == dn), None)
        if d is None or sorted(order) != sorted(c["label"] for c in d["categories"]):
            _err(e, f"figures.category_order.{dn} must list every category label of the dimension {dn}, once")
    if spec.get("twin_dimension") is not None:
        names = {d.get("name"): d for d in spec["sociodemographic"]}
        tw = spec["twin_dimension"]
        if tw not in names:
            _err(e, f"twin_dimension {tw!r} is not the name of a sociodemographic dimension")
        elif len(names[tw].get("categories", [])) != 2:
            _err(e, f"twin_dimension {tw!r} has {len(names[tw].get('categories', []))} categories; the pair of the most "
                    "evident modifications is formed over a dimension with two categories")
    for x in record_problems(spec):                                                        # V14 to V17
        _err(e, x)
    if e:
        raise SpecError("; ".join(e))
    return True


# ---------------------------------------------------------------- the pair of the most evident modifications
def period_words(spec):
    """V7, V23: (label, plural) of the period word of the spec, both given by it; (period, periods) where it gives
    neither. The code forms no plural."""
    per = spec.get("period") or {}
    if "label" not in per and "plural" not in per:
        return "period", "periods"
    return per["label"], per["plural"]


def combination(first, second, second_plural):
    """V8: (singular, plural) of a combination of two words of the spec: ("region-month", "region-months") where both
    are single words, else ("combination of European country and census", "combinations of European country and
    census")."""
    if " " in first.strip() or " " in second.strip():
        return f"combination of {first} and {second}", f"combinations of {first} and {second}"
    return f"{first}-{second}", f"{first}-{second_plural}"


def single_period(spec):
    """V9: True when the spec has one period (a cross-section)."""
    return len((spec.get("period") or {}).get("periods") or []) == 1


def area_period(spec, generic=False):
    """V8: (singular, plural) of the combination of the area and the period of the spec; generic=True uses the word
    "period" for the period (the data report). V9: with one period, the area itself ("area", "areas")."""
    if single_period(spec):
        return spec["area"]["label"], spec["area"]["plural"]
    P, Pp = ("period", "periods") if generic else period_words(spec)
    return combination(spec["area"]["label"], P, Pp)


CASE_FROM = ("published", "complement")                     # V27 (v1.5.0, D15)


def case_from(o):
    """V27: how the analysed case of an outcome is formed, published (default) or complement."""
    return (o or {}).get("case_from") or "published"


def case_measure(o):
    """V27: the measure of the analysed case of an outcome: outcomes[].case as published, or, with case_from complement,
    <denominator>_minus_<case>, the measure that hub/ingest.py complement() forms from the two."""
    if case_from(o) == "complement":
        return f"{o['denominator']}_minus_{o['case']}"
    return o["case"]


def case_from_problems(o, measures=None):
    """V27: a case_from that is not published or complement, or a complement without its denominator, with the
    denominator as its case, or with a measure that the source does not list."""
    al, cf, e = o.get("alias"), o.get("case_from"), []
    if cf is None or cf == "published":
        return e
    if cf not in CASE_FROM:
        return [f"outcome {al}: case_from {cf!r} must be published (the count as the source publishes it) or complement "
                f"(the denominator minus it). Question for the user: is the published share the unfavourable one?"]
    if not o.get("denominator"):
        e.append(f"outcome {al}: case_from complement needs outcomes[].denominator, the count from which the published "
                 f"count is subtracted. Question for the user: which measure of the source is the denominator?")
    elif o.get("case") == o.get("denominator"):
        e.append(f"outcome {al}: case_from complement with the denominator {o['case']!r} as its case would analyse "
                 f"nothing. Question for the user: which measure counts the published (favourable) cases?")
    elif measures:
        miss = [m for m in (o.get("case"), o["denominator"]) if m not in measures]
        if miss:
            e.append(f"outcome {al}: case_from complement needs {miss} among source.measures, so that the reader can form "
                     f"the denominator minus the published count. Question for the user: which columns hold them?")
    return e


def group_words(spec):
    """V25 (v1.5.0): (singular, plural) of the groups of a design with one grouping: the areas of the spec in design
    areas, the strata in design strata; in two_level the A-SD strata."""
    if design(spec) == "areas":
        return spec["area"]["label"], spec["area"]["plural"]
    if design(spec) == "strata":
        return "stratum", "strata"
    return f"{asd_words(spec)} stratum", f"{asd_words(spec)} strata"


def stratum_period(spec, generic=False):
    """V8: (singular, plural) of the combination of a stratum and the period of the spec ("stratum-month"); generic=True
    uses the word "period" (the data report). V9: with one period, the stratum itself ("stratum", "strata")."""
    if single_period(spec):
        return "stratum", "strata"
    if generic:
        return "stratum-period", "stratum-periods"
    return combination("stratum", *period_words(spec))


def asd_words(spec):
    """V8: the adjective of the A-SD strata, "region-sociodemographic", or "area-sociodemographic" (the term of the ESS
    preprint) where the area label has more than one word."""
    A = spec["area"]["label"]
    return "area-sociodemographic" if " " in A.strip() else f"{A}-sociodemographic"


def twin_dimension(spec):
    """The sociodemographic dimension over which the pair of the most evident modifications is formed (ESS
    Section 3, rule D5 of hub/derived.py; Johan, 2026-11-20): the dimension named in twin_dimension (source USER),
    otherwise the first dimension when it has two categories (source DEFAULT), otherwise none (source DEFAULT,
    and no pair is formed). Returns (name or None, source)."""
    if one_grouping(spec):                         # V25: no modification with one grouping, so no pair (D5 of derived.py);
        return None, "DEFAULT"                     # before the field (review of STOP B of v1.5.0, F2)
    if spec.get("twin_dimension") is not None:
        return spec["twin_dimension"], "USER"
    first = spec["sociodemographic"][0]
    if len(first["categories"]) == 2:
        return first["name"], "DEFAULT"
    return None, "DEFAULT"


def twin_map(spec):
    """strata_sociodem_id -> the stratum with the other category of the twin dimension and the same categories of
    the other dimensions; None when no pair is formed."""
    name, _ = twin_dimension(spec)
    if name is None:
        return None
    pos = [d["name"] for d in spec["sociodemographic"]].index(name)
    by_idx = {tuple(v["idx"]): v["sd"] for v in sociodem_index(spec).values()}
    out = {}
    for idx, sd in by_idx.items():
        other = list(idx)
        other[pos] = 1 - other[pos]
        out[sd] = by_idx[tuple(other)]
    return out


# ---------------------------------------------------------------- derived structure
def sociodem_index(spec):
    """strata_sociodem_id from the order of the dimensions and of their categories:
    id = 1 + sum_i index_i * prod_{j>i} size_j  (VT: men 1-6, women 7-12)."""
    dims = spec["sociodemographic"]
    sizes = [len(d["categories"]) for d in dims]
    out = {}

    def rec(i, labels, idxs):
        if i == len(dims):
            sid, mult = 1, 1
            for k in range(len(dims) - 1, -1, -1):
                sid += idxs[k] * mult
                mult *= sizes[k]
            out[tuple(labels)] = dict(sd=sid, idx=list(idxs))
            return
        for j, c in enumerate(dims[i]["categories"]):
            rec(i + 1, labels + [c["label"]], idxs + [j])
    rec(0, [], [])
    return out


def area_codes(spec):
    cats = spec["area"]["categories"]
    return [dict(label=c["label"], code=int(c.get("code", i + 1)), short=c.get("short", str(c.get("code", i + 1))))
            for i, c in enumerate(cats)]


def global_multiplier(spec):
    n_sd = 1
    for d in spec["sociodemographic"]:
        n_sd *= len(d["categories"])
    return 10 ** len(str(n_sd))


# ---------------------------------------------------------------- locking
def git_commit(path):
    try:
        return subprocess.check_output(["git", "-C", path, "rev-parse", "HEAD"], text=True,
                                       stderr=subprocess.DEVNULL).strip()
    except Exception:
        return None


def lock(spec_path, lock_dir=None):
    """Validates the spec and writes its lock. An invalid spec is refused (SpecError) and not locked. V13: a declaration
    of units outside the stratum grid needs its totals n and cases at locking."""
    spec = load(spec_path)
    miss = [x for o in spec["outcomes"] for x in outside_grid_problems(o, at_lock=True)]
    miss += text_problems(spec)                                                           # V18, C1
    miss += period_problems(spec)                                                         # V28 (v1.6.0)
    if miss:
        raise SpecError("; ".join(miss))
    sha = sha256_file(spec_path)
    rec = dict(spec=os.path.basename(spec_path), spec_sha256=sha,
               locked_at=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               toolkit_version=open(os.path.join(HUB_ROOT, "VERSION"), encoding="utf-8").read().strip(),   # scope H
               toolkit_commit=git_commit(HUB_ROOT), engine_commit=git_commit(os.path.join(HUB_ROOT, "engine")),
               profile=profmod.record(spec["source"]["profile"], os.path.dirname(os.path.abspath(spec_path))))   # V12
    pt = spec["source"].get("pdf_table")                                                  # V26 (v1.5.0)
    if pt:
        from hub import pdf_table as PT
        pp = PT.resolve_profile(pt["profile"], os.path.dirname(os.path.abspath(spec_path)))   # v1.6.0, 4.4
        rec["pdf_table"] = dict(profile=pt["profile"], profile_sha256=sha256_file(pp), pdf_sha256=pt["sha256"])
    out = lock_path(spec_path, lock_dir)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1)
    return rec


def lock_path(spec_path, lock_dir=None):
    """The lock file: beside the spec, or in lock_dir (an output folder) when the spec's own folder
    is not to be written, as for the specs of the tests."""
    root, _ = os.path.splitext(spec_path)
    if lock_dir:
        return os.path.join(lock_dir, os.path.basename(root) + ".lock.json")
    return root + ".lock.json"


def check_lock(spec_path, lock_dir=None):
    lp = lock_path(spec_path, lock_dir)
    if not os.path.exists(lp):
        raise SpecError(f"the spec is not locked: {lp} missing")
    with open(lp, encoding="utf-8") as f:
        rec = json.load(f)
    sha = sha256_file(spec_path)
    if sha != rec["spec_sha256"]:
        raise SpecError(f"the spec was changed after locking: SHA-256 {sha} differs from {rec['spec_sha256']}")
    check_profile_lock(spec_path, rec)
    if rec.get("pdf_table"):                                                              # V26 (v1.5.0)
        from hub import pdf_table as PT
        try:                                                                              # v1.6.0, 4.4
            pp = PT.resolve_profile(rec["pdf_table"]["profile"], os.path.dirname(os.path.abspath(spec_path)))
        except PT.PdfTableError:
            pp = None
        if not pp or not os.path.exists(pp) or sha256_file(pp) != rec["pdf_table"]["profile_sha256"]:
            raise SpecError(f"the table profile {rec['pdf_table']['profile']} was changed after locking, or is missing")
    return rec


def check_profile_lock(spec_path, rec):
    """V12: the profile of a locked spec is the one locked with it. A lock of v1.0.x holds no profile; a profile of
    profiles/ is then checked through MANIFEST.sha256 only, and a profile file given by its path stops the run."""
    with open(spec_path, encoding="utf-8") as f:
        pv = ((yaml.safe_load(f) or {}).get("source") or {}).get("profile")
    base = os.path.dirname(os.path.abspath(spec_path))
    if "profile" not in rec:
        if pv is not None and profmod.is_path(pv):
            raise SpecError(f"the lock holds no SHA-256 of the profile file {pv}: lock the spec again")
        return
    path = profmod.resolve(rec["profile"]["profile"], base)
    if not os.path.exists(path):
        raise SpecError(f"the profile {rec['profile']['profile']} locked with the spec is not found ({path})")
    sha = profmod.sha256(path)
    if sha != rec["profile"]["sha256"]:
        raise SpecError(f"the profile {rec['profile']['profile']} was changed after locking: SHA-256 {sha} differs from "
                        f"{rec['profile']['sha256']}")
