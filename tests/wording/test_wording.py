"""
Wording of the generated texts (Johan's review of 65c3feb, 2026-11-22): no article, verb or construction depends on
what a word of the spec names. A case word names an event in some specs (long wait, event, private choice) and a
person in others (user, respondent in poor health), a word may begin with a vowel (event, income), and the category
text of a stratum may be a noun (men) or a qualifier (with high income, in group 1). The four sentences of the review
in the test outputs of d32bac6: "the risk of a event" (legend of the band panel of the report sheet), "in a income
pattern" (Question 4 of the sheet), "Of the persons without a event" (Question 6 of the full report) and "Of the
users, ... arose" (Question 6 of the full report).

Bases: four runs that together reach every branch of the wording (run_analysis.run, no PDF): the long table of the
second structure (level publication, 3 dimensions, 4 periods, masked cells, an area-period not reported, a benchmark),
the microdata (2 dimensions, one period, a benchmark stated for the published direction), the golden Malmö case (2
outcomes with different case words, 3 dimensions) and the hand-computed case of minn (1 dimension that is not binary,
a stratum below minn, level publication).

Word sets: the words of every spec of the tests, read from the specs or from the programs that write them (golden VT,
golden Malmö, the long table and the microdata of the second structure, the specs of the known structure, the S8 toy,
the stress case, the hand-computed case of minn), and two more: VOWEL (an inpatient stay as the unit, outpatient
visits as the cases, islands, hours, income and education) and PERSON (children as the unit, unemployed people as
the cases, a person each, irregular plurals: European countries, censuses; an outcome label with a capital after its
first letter, GP visit).

For each base and word set, the spec of the base takes the words of the set: the unit, the case words and the label
of each outcome (repeated over the outcomes of the base), the area and the period (singular and plural), and the
labels of the dimensions (mapped onto those of the base in order, repeated where the set has fewer). The texts that
the user writes in a spec (purpose, direction, title, definition of a case, note on the data) are replaced by neutral
ones. The full report, the report sheet (HTML) and the data report are rendered from the locked results of the base,
and hub/check_report.check_wording() must find nothing in any of them (an article before a word of the spec, the
patterns of the review, a preposition or a verb before the words of a stratum, a plural formed with an s, a label
lower-cased, a hyphen that joins a word of more than one word). The analysis logs and HANDOFF.md of the bases,
written with their own words, are checked too.

Johan's review of f447220 (2026-11-22): every rendered report sheet (4 bases x 10 word sets) also passes
hub/check_report.check_sheet_layout(), every label and every word of its text inside its column and the page; and the
HYPHEN finding has a planted error with a clean control on the sheet of the long table of the second structure with its
own words: the clean sentence "Is the pattern of sex, age group and education the same in every area?" passes, and the
sentence of f447220, "Is the sex-age group-education pattern the same in every area?", is found. The VOWEL set has a
period of two words (academic year), the PERSON set an area of two words (European country).

v1.0.1 (Johan, STOP A of 2026-11-23):
- Request 1, a single period: a fifth base, the long table of the second structure restricted to its first quarter
  (one period with masked cells, which none of the other bases has), so that the sentences on masked cells are
  rendered with one period. check_wording() finds, with one period, any word for the combination of the area or a
  stratum with the period and the anomaly rule (CROSS-SECTION). The planted error of the golden Malmö sheet, with its
  clean control, is in tests/golden/malmo/test_malmo.py.
- Request 2, a count of one: every base is rendered again with every count of its locked results (unit count) and of
  its data report set to 1, with its own words and with those of the PERSON set, and check_wording() must find no
  count of one before a plural (COUNT ONE) in the full report with its tables and captions, the report sheet, the data
  report and the lines of Figure 1. Planted error and clean control on the long table of the second structure with the
  words of the golden VT spec: the clean sentence "The publisher masked 1 stratum-month in 1 region-month, 1 contact"
  passes, and the sentence of the request, "The publisher masked 1 stratum-months in 1 region-months, 1 contacts", is
  found.

v1.1.0, item 4 (the known defect of v1.0.1): for every base, hub/check_report.check_period_count() finds that the section
Checks of the full report counts the periods of the analysis, and names those of the source where they differ (clean
controls: "(4 quarters)" for the long table, "(1 table)" for Malmö, "(1 of the 4 quarters of the source)" for the long
table with one quarter). Planted error: the sentence of v1.0.1 for the base of one quarter, "(4 quarters)", is found.

v1.2.0 (task of 2026-11-24, items 4 and 5; Johan, review of STOP A): two more bases from synthetic exports of the
statistical database (tests/synthetic/make_sdb.py) with units outside the stratum grid declared (outcomes[].outside_grid):
the monthly export of six months analysed for four of them (February to May, not from the first), and its annual twin,
one period. Their words are an eleventh word set. For every base, hub/check_report.check_period_range() finds that the
report sheet, the full report with its captions and the lines of Figure 1 name the periods of the analysis, not those of
the source, and that no report writes the keys periods.first and periods.last (clean controls). Planted errors on the
sheet of the monthly base: the range of the source ("January 2025 to June 2025") and its count ("6 months pooled") are
found. The sentences on the units outside the grid are checked by check_wording() with every word set and with every
count 1 (a count of one, and with one period the areas, not a combination of the area and the period).

The planted errors of the four patterns, with a clean control, are in tests/planted_errors/test_planted_errors.py.
v1.4.0 (F2 of the review of v1.3.0): an eighth base, the monthly export of v1.2.0 with the fields of S1, S2, Q3 and Q4 of
v1.3.0 (make_sdb.record_fields(): status preliminary, rerun_of, two known breaks and a left-out region-month), so that
their sentences are rendered with every word set and every count 1, as build prompt 3.1 asks of a rule that takes words
from the specification; until v1.3.0 they were rendered only with the words of the matrix test.
v1.4.0 (W1): Question 2 of the sheet of the second_long base reads "largest for <stratum>", and, with the words of its
top stratum replaced by "with high income", "largest in the stratum (with high income)"; both pass check_wording(), and the
planted "largest for with high income" is found.
v1.4.0 (W2): the eighth base has units.person false, so that the sentence that the counts are not of persons is
rendered with every word set and every count 1; check_person_sentence() passes on it and on second_long (units.person
true), and finds the sentence removed from the first and planted in the second.
v1.4.0 (J5): the eighth base is in mode exceptions with both rules of the request applied (minn 1, and the units outside
the grid declared), so that their sentences in "Data and strata" are rendered with every word set and every count 1.
v1.5.0 (task item c; D5): two more bases, the designs with one grouping (tests/synthetic/make_one.py): design areas and
design strata over four quarters with masked cells, a benchmark and an area-quarter not reported, so that every sentence
of the reports with one grouping is rendered with every word set and every count 1.
v1.6.0 (task item 1.3; #9 b, D19 and F1 of the plan): the source of the benchmark (second_long) written as a sentence
with its full stop ("The benchmark set by the article.") and as a noun phrase without one, and the reason, the event and
the meaning (the base with the record fields) without their own, are each written with one full stop in the full
report and the data report, and no report holds a doubled full stop (C35); clean controls, as the planted errors are in
tests/planted_errors/.
v1.6.0 (task item 2.1; #9 a, G1, G8, D5): the clauses of the benchmark met by the groups with the counts 0, 1 and 2 in
every combination (second_long in two_level, and the two designs with one grouping), the overall share met and not
met: Question 1 of the full report writes "none" and 1 with "its", 2 with "their", the English sheet "in <n> of" or, for
0, "but in none of" and "or in any of", and check_wording() finds nothing; planted, "1 met it by their" and "0 met it by
their" are found (C36).
v1.6.0 (task item 4.3; D10, V29, F29): second_long gives outcomes[].denominator_definition, and its full report writes
"Denominator: <text>." once in the definition of the outcome, which every word set renders; the golden Malmö base,
without the field, writes no denominator.
Run: python tests/wording/test_wording.py [--out <folder>]
"""
import argparse
import copy
import html
import importlib.util
import itertools
import json
import os
import re
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
import run_analysis  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "tests", "synthetic"))
import make_sdb  # noqa: E402
import make_one  # noqa: E402
from hub import build_strata, check_report as C, keys as K, report_full, report_sheet, spec as specmod  # noqa: E402

EXTRA = {
    "VOWEL": dict(units={"singular": "inpatient stay", "plural": "inpatient stays"},
                  cases=[{"singular": "outpatient visit", "plural": "outpatient visits"}], labels=["Outpatient visit"],
                  area=("island", "islands"), period=("academic year", "academic years"),
                  dims=["income", "education", "age group"]),
    "PERSON": dict(units={"singular": "child", "plural": "children"},
                   cases=[{"singular": "unemployed person", "plural": "unemployed people"}], labels=["GP visit"],
                   area=("European country", "European countries"), period=("census", "censuses"),
                   dims=["occupation", "household type"]),
}


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def yaml_spec(path):
    with open(path, encoding="utf-8") as f:
        return specmod.with_defaults(yaml.safe_load(f))


def words_of(sp):
    """The words of a spec: unit, case words and labels of the outcomes, area, period, dimension labels."""
    per = sp.get("period") or {}
    return dict(units=dict(sp["units"]), cases=[dict(o["case_words"]) for o in sp["outcomes"]],
                labels=[o["label"] for o in sp["outcomes"]], area=(sp["area"]["label"], sp["area"]["plural"]),
                period=(per.get("label", "period"), per.get("plural", per.get("label", "period") + "s")),
                dims=[d.get("label", d["name"]) for d in sp["sociodemographic"]])


def word_sets(work):
    """The words of every spec of the tests, and the extra sets."""
    out = {}
    out["golden VT"] = words_of(yaml_spec(os.path.join(ROOT, "tests", "golden", "vt", "spec.yaml")))
    out["golden Malmö"] = words_of(yaml_spec(os.path.join(ROOT, "tests", "golden", "malmo", "spec.yaml")))
    out["second_long"] = words_of(yaml_spec(os.path.join(ROOT, "tests", "synthetic", "second_long.yaml")))
    out["second_microdata"] = words_of(yaml_spec(os.path.join(ROOT, "tests", "synthetic", "second_microdata.yaml")))
    syn = load_module("test_synthetic", os.path.join(ROOT, "tests", "synthetic", "test_synthetic.py"))
    out["known structure"] = words_of(specmod.with_defaults(copy.deepcopy(syn.KNOWN)))
    toy = load_module("test_toy", os.path.join(ROOT, "tests", "golden", "s8", "test_toy.py"))
    d = os.path.join(work, "specs", "s8")
    os.makedirs(d, exist_ok=True)
    out["S8 toy"] = words_of(yaml_spec(toy.write_inputs(toy.workbook(), d)))
    stress = load_module("test_stress", os.path.join(ROOT, "tests", "stress", "test_stress.py"))
    d = os.path.join(work, "specs", "stress")
    os.makedirs(d, exist_ok=True)
    out["stress"] = words_of(yaml_spec(stress.make(d)))
    minn = load_module("test_minn", os.path.join(ROOT, "tests", "minn", "test_minn.py"))
    d = os.path.join(work, "specs", "minn")
    os.makedirs(d, exist_ok=True)
    out["minn"] = words_of(yaml_spec(minn.write_inputs(d)))
    d = os.path.join(work, "specs", "sdb_words")                            # v1.2.0
    os.makedirs(d, exist_ok=True)
    x = make_sdb.write_export(os.path.join(d, "words.xlsx"))
    out["statistical database"] = words_of(specmod.with_defaults(make_sdb.spec(x, make_sdb.MONTHS[1:5], "socialstyrelsen_sdb",
                                                                               sv=False)))
    out.update(copy.deepcopy(EXTRA))
    return out, minn


SDB_OUT = {("Region B", "2025-02"): {"sex": {"0–17": (5, 1), "18–64": (7, 2)}},
           ("Region C", "2025-04"): {"age": {"Kvinnor": (3, 1)}}}


def sdb_spec(d, yearly, record=False):
    """v1.2.0: a synthetic export of the statistical database with units outside the stratum grid declared, the monthly
    export analysed for February to May (four of its six months) or its annual twin; the spec is the draft of stage 1,
    which gives the declared totals. v1.4.0 (F2): with record, the monthly spec also carries the status preliminary,
    rerun_of, two known breaks and a left-out region-month (make_sdb.record_fields())."""
    os.makedirs(d, exist_ok=True)
    name = "sdb_year" if yearly else "sdb_month"
    x = make_sdb.write_export(os.path.join(d, f"{name}.xlsx"), monthly=not yearly, outside=SDB_OUT)
    if yearly:
        prof, periods = "socialstyrelsen_sdb_year", ["2025"]
    else:
        with open(os.path.join(ROOT, "profiles", "socialstyrelsen_sdb.yaml"), encoding="utf-8") as f:
            p = yaml.safe_load(f)
        p["profile"] = "sdb_month"
        p["layout"].pop("index_columns", None)                   # v1.3.0: the profile leaves it out itself
        with open(os.path.join(d, "sdb_month_profile.yaml"), "w", encoding="utf-8") as f:
            yaml.safe_dump(p, f, sort_keys=False, allow_unicode=True)
        prof, periods = "sdb_month_profile.yaml", make_sdb.MONTHS[1:5]
    og = {"meaning": "Contacts whose sex or age group falls outside the published categories.",
          "source": "Units planted by the tests"}
    sp = make_sdb.spec(x, periods, prof, sid=f"SYN-20261124-{name.replace('_', '-')}", outside_grid=og, sv=False)
    if record:                                                                                 # v1.4.0, F2
        sp = make_sdb.record_fields(sp)
    path = make_sdb.write_spec(sp, os.path.join(d, f"{name}.yaml"))
    _, res, files = run_analysis.stage1(path, os.path.join(d, "stage1"))
    with open(files["spec_draft"], encoding="utf-8") as f:
        draft = yaml.safe_load(f)
    return make_sdb.write_spec(draft, path)


def key_rows(bo, pid):
    """v1.2.0: the keys files of a run (full report, report sheets, figures), as (label, rows) for check_period_range()."""
    import csv
    out = []
    for fn in sorted(os.listdir(bo)):
        if fn.startswith(pid) and fn.endswith("keys.csv"):
            with open(os.path.join(bo, fn), encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            for r in rows:
                r.setdefault("section", r.get("figure", fn))
            out.append((fn, rows))
    return out


def with_words(base, w):
    """The spec of a base with the words of a set and neutral texts of the user."""
    s = copy.deepcopy(base)
    s["units"] = dict(w["units"])
    for i, o in enumerate(s["outcomes"]):
        o["case_words"] = dict(w["cases"][i % len(w["cases"])])
        o["label"] = w["labels"][i % len(w["labels"])] if len(s["outcomes"]) <= len(w["labels"]) else \
            f"{w['labels'][i % len(w['labels'])]} {i + 1}"
        o["direction"] = "The direction is stated in the spec."
    s["area"]["label"], s["area"]["plural"] = w["area"]
    s["period"]["label"], s["period"]["plural"] = w["period"]
    for i, d in enumerate(s["sociodemographic"]):
        d["label"] = w["dims"][i % len(w["dims"])]
    s["purpose"] = "Test of the wording."
    s["report"] = {"title": "Test of the wording"}
    return s


def sheet_text(h):
    t = re.sub(r"<style.*?</style>", " ", h, flags=re.S)
    t = re.sub(r"<svg.*?</svg>", " ", t, flags=re.S)           # the figures: labels and numbers, no sentences
    t = re.sub(r"<sup>.*?</sup>", " ", t, flags=re.S)           # the letters of the footnotes
    t = t.replace("</span><span", "</span> <span")                 # v1.0.1: adjacent spans read as two words
    t = re.sub(r"</(?:p|td|th|h1|h2|div|span class='qt')>", ". ", t)
    return html.unescape(re.sub(r"<[^>]+>", "", t))


def figure1_lines(R, spec):
    """The lines of text of Figure 1 (hub/figures/fig1_flow.py), drawn into a temporary folder (v1.0.1)."""
    from hub.figures import fig1_flow
    got, keep = [], fig1_flow.save

    def grab(fig, out, **kw):
        import matplotlib.pyplot as plt
        got.extend(t.get_text() for ax in fig.axes for t in ax.texts)
        plt.close(fig)
    fig1_flow.save = grab
    try:
        fig1_flow.draw(R, spec, tempfile.mkdtemp(prefix="fig1_"), [])
    finally:
        fig1_flow.save = keep
    return got


def counts_one(res_json):
    """v1.0.1, request 2: the locked results with every count (unit count) set to 1."""
    r = copy.deepcopy(res_json)
    for v in r["scalars"].values():
        if v.get("unit") == "count":
            v["value"] = 1
    return r


def data_one(rep):
    """v1.0.1, request 2: the data report with every count of an outcome set to 1."""
    r = copy.deepcopy(rep)
    for c in r["checks"].values():
        if isinstance(c, dict):
            for k_, v in c.items():
                if isinstance(v, int) and not isinstance(v, bool):
                    c[k_] = 1
    return r


def render(R, spec, out, pid, figures, one=False):
    """The full report (Markdown), the report sheet (HTML text) and the data report of a spec on the results R;
    one=True (v1.0.1): every count of the data report set to 1, and the lines of Figure 1."""
    blocks = report_full.report_class(spec)(R, spec, figures).build()                      # v1.5.0: by design
    rendered, rows = report_full.render(R, blocks)
    full = report_full.to_markdown(rendered)
    outs = spec["outcomes"]
    sheets = [report_sheet.sheet_class("en", spec)(R, spec, outs[i:i + 3]).document() for i in range(0, len(outs), 3)]
    with open(os.path.join(out, f"{pid}_data_report.json"), encoding="utf-8") as f:
        rep = json.load(f)
    data = build_strata.data_report_md(spec, data_one(rep) if one else rep)
    tx = dict(full=full, sheet=" ".join(sheet_text(h) for h in sheets), data=data)
    if one:
        tx["Figure 1"] = ". ".join(figure1_lines(R, spec))
    return tx, sheets


def full_stops(bname, spec, res_json, bo, pid, figs):
    """v1.6.0 (task item 1.3; #9 b, D19 and F1 of the plan): the quoted texts inside a sentence with one full stop each,
    with and without their own. second_long: the source of the benchmark written as a sentence with its full stop
    ("The benchmark set by the article.") and as a noun phrase without one. The base with the record fields: the reason
    of the left-out area-period, the event of a break and the meaning of the units outside the grid without their full
    stop. The full report, the sheet and the data report hold no doubled full stop (C35). Returns (name, ok, detail)."""
    sp3, rj = copy.deepcopy(spec), copy.deepcopy(res_json)
    bad = []
    if bname == "second_long":
        i, o = next((i, o) for i, o in enumerate(sp3["outcomes"]) if o.get("benchmark"))
        variants = ["The benchmark set by the article.", "the national target of the test"]
    else:
        variants = [None]
    for src in variants:
        want = []
        if src is not None:
            o["benchmark"]["source"] = src
            rj["scalars"][f"{o['alias']}.bm.source"]["value"] = src
            want.append(f"met at or below it. Source of the benchmark: {src}{'' if src.endswith('.') else '.'} ")
        else:
            x = sp3["exclude_area_periods"][0]
            x["reason"] = x["reason"].rstrip(".")
            b = sp3["source"]["breaks"][0]
            b["event"] = b["event"].rstrip(".")
            og = next(o_["outside_grid"] for o_ in sp3["outcomes"] if o_.get("outside_grid"))
            og["meaning"] = og["meaning"].rstrip(".")
            want += [f"Reason: {x['reason']}. Source: ", f"{b['event']}. Source: ", f"{og['meaning']}. Source: "]
        tx, sheets = render(K.Results(rj, sp3), sp3, bo, pid, figs)
        if src is None:                                  # the data report reads the breaks from its own record
            with open(os.path.join(bo, f"{pid}_data_report.json"), encoding="utf-8") as f:
                rep = json.load(f)
            for b_ in rep["checks"]["breaks"]:
                b_["event"] = b_["event"].rstrip(".")
            tx["data"] = build_strata.data_report_md(sp3, rep)
        flat = {k_: re.sub(r"\s+", " ", v) for k_, v in tx.items()}
        bad += [w for w in want if w not in flat["full"]]
        if src is None:
            bad += [f"data report: {w}" for w in want[1:] if w not in flat["data"]]
        texts = dict(full=C.export_text(tx["full"]), data=C.export_text(tx["data"]))
        texts.update({f"sheet {j + 1}": html.unescape(re.sub(r"<[^>]+>", " ", h)) for j, h in enumerate(sheets)})
        bad += [f"{k_}: ...{v[max(0, m.start() - 40):m.end()]!r}" for k_, v in texts.items()
                for m in C.DOUBLE_STOP.finditer(v)]
    what = ("the source of the benchmark, with and without its own full stop" if bname == "second_long" else
            "the reason, the event and the meaning without their own full stop")
    return (f"1.3 ({bname}): {what}, written with one full stop in the full report and the data report, and no doubled "
            f"full stop in any report (C35)", not bad, "; ".join(bad)[:300])


def bm_counts(bname, spec, res_json, figs):
    """v1.6.0 (task item 2.1; #9 a, G1, comment 1 of #9, G8, D5): the clauses of the benchmark met by the groups with
    the counts 0, 1 and 2, every combination of the three clauses of two_level and each count of a design with one
    grouping, the overall share met and not met. Question 1 of the full report writes each clause by the rule ("none"
    with "its", 1 with "its", 2 with "their") and check_wording() finds nothing (C36); the English sheet writes "in <n>
    of" for 1 and 2 and "but in none of" or "or in any of" for 0. Planted: "1 met it by their" and "0 met it by their"
    found by C36. Returns [(name, ok, detail)]."""
    if not any(o.get("benchmark") for o in spec["outcomes"]):      # design strata of make_one: a benchmark added here
        spec, res_json = copy.deepcopy(spec), copy.deepcopy(res_json)
        spec["outcomes"][0]["benchmark"] = dict(value=20, source="a benchmark added by the test")
        a0 = spec["outcomes"][0]["alias"]
        S_ = lambda v, u: dict(value=v, lo=None, hi=None, unit=u, source="test")
        res_json["scalars"].update({f"{a0}.bm.value": S_(20.0, "percent"), f"{a0}.bm.met": S_(1, "flag"),
                                    f"{a0}.bm.diff": S_(-0.5, "points"), f"{a0}.bm.diff_abs": S_(0.5, "points"),
                                    f"{a0}.bm.strata_met": S_(0, "count"),
                                    f"{a0}.bm.source": S_("a benchmark added by the test", "text")})
    al = next(o["alias"] for o in spec["outcomes"] if o.get("benchmark"))
    two = specmod.design(spec) == "two_level"
    keys = ([f"{al}.bm.areas_crude_met", f"{al}.bm.areas_ear_met", f"{al}.bm.strata_met"] if two
            else [f"{al}.bm.strata_met"])
    w = lambda c: "none" if c == 0 else str(c)
    its = lambda c: "its" if c in (0, 1) else "their"
    bad, n, texts = [], 0, {}
    for cnts in itertools.product((0, 1, 2), repeat=len(keys)):
        for met in (1, 0):
            rj = copy.deepcopy(res_json)
            for kk, c in zip(keys, cnts):
                rj["scalars"][kk]["value"] = c
            rj["scalars"][f"{al}.bm.met"]["value"] = met
            rj["scalars"][f"{al}.bm.diff_abs"]["value"] = 0.5
            R = K.Results(rj, spec)
            rep = report_full.report_class(spec)(R, spec, figs)
            text = re.sub(r"\s+", " ", report_full.render(R, [("p", "Question 1", rep.q1(al))])[0][0][2])
            texts[(cnts, met)] = text
            if two:
                a, e, s_ = cnts
                want = (f"met it by {its(a)} crude share and {w(e)} by {its(e)} EAR, and {w(s_)} of the ", 
                        f"A-SD strata by {its(s_)} share.", f", {w(a)} met it by ")
            else:
                want = (f", {w(cnts[0])} met it by {its(cnts[0])} share.",)
            nf, lines = C.check_wording(spec, text)
            sh = report_sheet.sheet_class("en", spec)(R, spec, spec["outcomes"][:3]).q1_benchmark(al)
            c0 = cnts[0]
            sw = ((" but in none of the " if met else " or in any of the ") if c0 == 0 else f" in {c0} of ")
            n += 1
            miss = [x for x in want if x not in text] + ([] if sw in sh else [f"sheet: {sw!r} in {sh!r}"])
            if miss or nf:
                bad.append(f"{cnts}, met {met}: {miss} {lines[1:2]}")
    out = [(f"2.1 ({bname}): the benchmark met by the groups with the counts 0, 1 and 2 ({n} cases), each clause by the "
            f"rule in Question 1 of the full report and on the English sheet, no finding of check_wording() (C36)",
            not bad, "; ".join(bad)[:400])]
    one_ = texts[((1,) * len(keys), 1)]
    zero = texts[((0,) * len(keys), 1)]
    p1 = one_.replace("1 met it by its", "1 met it by their", 1)
    p0 = zero.replace("none met it by its", "0 met it by their", 1)
    f1, l1 = C.check_wording(spec, p1)
    f0, l0 = C.check_wording(spec, p0)
    out.append((f"2.1 ({bname}), planted: '1 met it by their' and '0 met it by their' are found (C36)",
                p1 != one_ and p0 != zero and f1 >= 1 and f0 >= 1 and "COUNT POSSESSIVE" in l1[1] and "zero" in l0[1],
                f"{l1[1:2]} {l0[1:2]}"))
    return out


def one_period_spec(d):
    """v1.0.1, request 1: the long table of the second structure restricted to its first quarter, written to d."""
    p = os.path.join(ROOT, "tests", "synthetic", "second_long.yaml")
    with open(p, encoding="utf-8") as f:
        sp = yaml.safe_load(f)
    sp["id"] = "SYN-20261123-second-long-q1"
    sp["purpose"] = "Test of the wording with a single quarter and masked cells."
    sp["period"]["periods"] = sp["period"]["periods"][:1]
    for x in sp["source"]["files"]:
        x["path"] = os.path.normpath(os.path.join(os.path.dirname(p), x["path"]))
    for o in sp["outcomes"]:
        o.pop("checksums", None)
    os.makedirs(d, exist_ok=True)
    out = os.path.join(d, "second_long_q1.yaml")
    with open(out, "w", encoding="utf-8") as f:
        yaml.safe_dump(sp, f, sort_keys=False, allow_unicode=True)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="wording_")
    os.makedirs(out, exist_ok=True)
    res = []
    chk = lambda name, ok, d="": res.append((name, bool(ok), d))
    sets, minn = word_sets(out)
    chk(f"word sets: {len(sets)} ({', '.join(sets)})", len(sets) == 11)
    d = os.path.join(out, "specs", "minn_base")
    os.makedirs(d, exist_ok=True)
    bases = [("second_long", os.path.join(ROOT, "tests", "synthetic", "second_long.yaml")),
             ("second_microdata", os.path.join(ROOT, "tests", "synthetic", "second_microdata.yaml")),
             ("golden Malmö", os.path.join(ROOT, "tests", "golden", "malmo", "spec.yaml")),
             ("minn", minn.write_inputs(d)),
             ("second_long, one period", one_period_spec(os.path.join(out, "specs", "second_long_one"))),   # v1.0.1
             ("statistical database, months 2 to 5 of 6", sdb_spec(os.path.join(out, "specs", "sdb_month"), False)),  # v1.2.0
             ("statistical database, one year", sdb_spec(os.path.join(out, "specs", "sdb_year"), True)),
             ("statistical database, months 2 to 5, with the record fields",                              # v1.4.0, F2
              sdb_spec(os.path.join(out, "specs", "sdb_record"), False, record=True))]
    one = make_one.write(os.path.join(out, "specs", "one_grouping"), ["one_areas", "one_strata"])    # v1.5.0, D5
    bases += [("design areas, four quarters", one["one_areas"]), ("design strata, four quarters", one["one_strata"])]
    n_one, n_one_texts = 0, 0
    total, texts = 0, 0
    sheet_files = []
    for bname, sp_path in bases:
        bo = os.path.join(out, "base_" + re.sub(r"\W+", "_", bname))
        try:
            run_analysis.run(sp_path, bo, pdf=False, package=False, skip_manifest=True)
        except Exception as e:                                   # noqa: BLE001
            chk(f"base {bname}: the run passes every check", False, str(e)[:300])
            continue
        spec = specmod.load(sp_path)
        pid = spec["id"]
        with open(os.path.join(bo, f"{pid}_results_locked.json"), encoding="utf-8") as f:
            res_json = json.load(f)
        R0 = K.Results(res_json, spec)
        strata = list(R0.words.values())
        if bname in ("second_long", "statistical database, months 2 to 5, with the record fields"):   # W2 (v1.4.0)
            full_ = open(os.path.join(bo, f"{pid}_full_report.md"), encoding="utf-8").read()
            sh_ = open(os.path.join(bo, f"{pid}_report_sheet.html"), encoding="utf-8").read()
            person = specmod.unit_is_person(spec)
            sent = f"The counts are of {spec['units']['plural']}, not of persons"
            clean = C.check_person_sentence(spec, full_)[0] + C.check_person_sentence(spec, sh_)[0]
            planted = (full_.replace(sent, "The counts", 1) if not person else
                       full_.replace("Methods\n\n", f"Methods\n\n{sent}. ", 1))
            chk(f"W2 ({bname}, units.person {person}): the sentence that the counts are not of persons stands in the full "
                f"report and the sheet {'only where the unit is not a person' if person else 'where the unit is not a person'}"
                f" (clean control), and the planted {'sentence' if person else 'removal'} is found",
                clean == 0 and (sent in full_) == (not person) and planted != full_
                and C.check_person_sentence(spec, planted)[0] == 1, f"{clean}")
        if bname == "statistical database, months 2 to 5, with the record fields":                  # J5 (v1.4.0)
            full_ = open(os.path.join(bo, f"{pid}_full_report.md"), encoding="utf-8").read()
            n_ra = len(spec["rules_applied"])
            chk(f"J5 ({bname}): both rules of the request applied stand in Data and strata with their cases (C29 passes, "
                f"{n_ra} rules), and pass check_wording() above",
                n_ra == 2 and C.check_rules_applied(spec, full_)[0] == 0 and re.sub(r"\s+", " ", full_).count(C.RULE_SENTENCE) == 2)
        if bname == "second_long":                       # W1 (v1.4.0): the guard of Question 2, and its planted error
            al = spec["outcomes"][0]["alias"]
            shw = report_sheet.Sheet(R0, spec, spec["outcomes"][:3])
            sid = int(R0.S[al + ".d.gamma_msq_top_sd"]["value"])
            q_plain = re.sub(r"<[^>]+>", "", shw.q2(al))
            shw.words[sid] = "with high income"
            q_prep = re.sub(r"<[^>]+>", "", shw.q2(al))
            g_ok = C.check_wording(spec, q_prep, ["with high income"])[0]
            g_bad = C.check_wording(spec, q_prep.replace("largest in the stratum (with high income).",
                                                         "largest for with high income."), ["with high income"])[0]
            g_for = C.check_wording(spec, q_plain, [R0.words[sid]])[0]
            chk("W1: Question 2 reads 'largest for <stratum>' (no finding), and 'largest in the stratum (<stratum>)' where "
                "the words begin with a preposition (no finding); the planted 'largest for with high income' is found",
                "The departures were largest for " in q_plain and q_prep.endswith("largest in the stratum (with high income).")
                and g_ok == 0 and g_for == 0 and g_bad >= 1, f"{q_plain[-60:]} / {q_prep[-60:]} / {g_ok} {g_for} {g_bad}")
        if bname in ("second_long", "golden Malmö"):                     # v1.6.0, task item 4.3 (V29, F29)
            full_ = open(os.path.join(bo, f"{pid}_full_report.md"), encoding="utf-8").read()
            dd = spec["outcomes"][0].get("denominator_definition")
            got_ = re.findall(r"Denominator: [^\n]*?\.(?= |\n|$)", full_)
            chk(f"4.3 ({bname}): the definition of the outcome in the Analysis summary "
                + (f"writes 'Denominator: {dd}.' once" if dd else "writes no denominator, since the spec gives none"),
                got_ == [f"Denominator: {dd}."] if dd else not got_, str(got_)[:200])
        figs = []
        for fn in sorted(os.listdir(bo)):                        # the figures of the run, for the captions
            m = re.fullmatch(re.escape(pid) + r"_(fig\w+?)(?:_(\w+))?\.png", fn)
            if m:
                figs.append((m.group(1), m.group(2) if m.group(2) in {o["alias"] for o in spec["outcomes"]} else None,
                             os.path.join(bo, fn)))
        if bname in ("second_long", "statistical database, months 2 to 5, with the record fields"):   # v1.6.0, 1.3
            chk(*full_stops(bname, spec, res_json, bo, pid, figs))
        if bname in ("second_long", "design areas, four quarters", "design strata, four quarters"):  # v1.6.0, 2.1
            for r_ in bm_counts(bname, spec, res_json, figs):
                chk(*r_)
        own = []                                                 # the analysis log and HANDOFF.md, with the base's words
        for fn in (f"{pid}_analysis_log.md", "HANDOFF.md"):
            with open(os.path.join(bo, fn), encoding="utf-8") as f:
                own.append(f.read())
        aside = [o["direction"] for o in spec["outcomes"]] + [spec["purpose"]] + \
            [o["benchmark"]["source"] for o in spec["outcomes"] if o.get("benchmark")]
        nf, lines = C.check_wording(spec, "\n".join(own), strata, set_aside=aside)
        total += nf
        texts += 2
        chk(f"base {bname}: the analysis log and HANDOFF.md, words of the base", nf == 0, "; ".join(lines[1:4]))
        for wname, w in sets.items():
            sp2 = with_words(spec, w)
            R = K.Results(res_json, sp2)
            try:
                tx, sheets = render(R, sp2, bo, pid, figs)
            except Exception as e:                               # noqa: BLE001
                chk(f"base {bname}, words of {wname}: rendered", False, f"{type(e).__name__}: {str(e)[:200]}")
                continue
            bad = []
            for tname, t in tx.items():
                nf, lines = C.check_wording(sp2, t, strata)
                total += nf
                texts += 1
                if nf:
                    bad.append(f"{tname}: " + "; ".join(lines[1:4]))
            chk(f"base {bname}, words of {wname}: full report, report sheet and data report", not bad, " | ".join(bad))
            for i, h in enumerate(sheets):
                stem = re.sub(r"\W+", "_", bname) + "__" + re.sub(r"\W+", "_", wname)
                fn = os.path.join(out, "sheets", f"{stem}_{i + 1}.html")
                os.makedirs(os.path.dirname(fn), exist_ok=True)
                with open(fn, "w", encoding="utf-8") as f:
                    f.write(h)
                sheet_files.append(fn)
            if bname == "second_long" and wname == "second_long":            # HYPHEN: planted error, clean control
                clean = "Is the pattern of sex, age group and education the same in every area?"
                planted = "Is the sex-age group-education pattern the same in every area?"
                nf0, l0 = C.check_wording(sp2, tx["sheet"], strata)
                nf1, l1 = C.check_wording(sp2, tx["sheet"].replace(clean, planted, 1), strata)
                chk("HYPHEN clean control: the sheet of the long table with its own words holds the clean sentence and "
                    "passes", clean in tx["sheet"] and nf0 == 0, l0[0])
                chk("HYPHEN planted error: 'Is the sex-age group-education pattern ...' is found",
                    nf1 >= 1 and any(x.strip().startswith("HYPHEN (dimension 'age group')") for x in l1), "; ".join(l1[:3]))
        # v1.0.1, request 2: every count set to 1, with the words of the base and of the PERSON set
        R1 = counts_one(res_json)
        for wname in (bname if bname in sets else None, "PERSON"):
            w = sets.get(wname) if wname else None
            sp1 = with_words(spec, w) if w else spec
            try:
                tx1, _ = render(K.Results(R1, sp1), sp1, bo, pid, figs, one=True)
            except Exception as e:                               # noqa: BLE001
                chk(f"base {bname}, words of {wname or 'the base'}, every count 1: rendered", False,
                    f"{type(e).__name__}: {str(e)[:200]}")
                continue
            bad = []
            for tname, t in tx1.items():
                nf, lines = C.check_wording(sp1, t, strata, set_aside=aside if not w else ())
                n_one += nf
                n_one_texts += 1
                if nf:
                    bad.append(f"{tname}: " + "; ".join(lines[1:4]))
            chk(f"base {bname}, words of {wname or 'the base'}, every count 1: the full report with its tables and "
                f"captions, the report sheet, the data report and Figure 1 hold no count of one before a plural",
                not bad, " | ".join(bad))
        # v1.1.0, item 4: the period count of the section Checks, with the words of the base (C20)
        tx0 = render(R0, spec, bo, pid, figs)[0]
        full0 = tx0["full"]
        # v1.2.0, item 5: the periods named where a report describes the analysis (C20, check_period_range)
        texts0 = [("report sheet", tx0["sheet"], "en"), ("full report", full0, "en"),
                  ("Figure 1", ". ".join(figure1_lines(R0, spec)), "en")]
        npr, lpr = C.check_period_range(R0, spec, texts0, key_rows(bo, pid))
        chk(f"base {bname}: the report sheet, the full report with its captions and Figure 1 name the periods of the "
            f"analysis, and no report writes periods.first or periods.last (clean control)", npr == 0, "; ".join(lpr))
        if bname == "statistical database, months 2 to 5 of 6":       # v1.2.0, item 5: planted errors on the sheet
            a_, b_ = R0.render("periods.analysis_first", "period")[0], R0.render("periods.analysis_last", "period")[0]
            sf, sl = R0.render("periods.first", "period")[0], R0.render("periods.last", "period")[0]
            n_a, n_s = R0.S["periods.analysis_n"]["value"], R0.S["periods.n"]["value"]
            clean_r, clean_c = f"{a_} to {b_}", f"{n_a} months pooled"
            for what, old, new in (("range", clean_r, f"{sf} to {sl}"), ("count", clean_c, f"{n_s} months pooled")):
                t1 = [("report sheet", tx0["sheet"].replace(old, new, 1), "en")] + texts0[1:]
                nf1, l1 = C.check_period_range(R0, spec, t1)
                chk(f"PERIOD RANGE planted error: the {what} of the source on the sheet ('{new}') is found; the clean "
                    f"sheet holds '{old}'", old in tx0["sheet"] and nf1 >= 1, "; ".join(l1[:3]))
        npc, lpc = C.check_period_count(R0, spec, full0)
        chk(f"base {bname}: the section Checks counts the periods of the analysis, and those of the source where they "
            f"differ (clean control)", npc == 0, "; ".join(lpc))
        if bname == "second_long, one period":                # PERIOD COUNT: planted error (the sentence of v1.0.1)
            clean = "(1 of the 4 quarters of the source)"
            nf1, l1 = C.check_period_count(R0, spec, full0.replace(clean, "(4 quarters)", 1))
            chk("PERIOD COUNT planted error: 'The quarter of the analysis is that of the specification (4 quarters)', the "
                "sentence of v1.0.1 for one quarter of four, is found; the clean sentence holds (1 of the 4 quarters of the "
                "source)", clean in full0 and nf1 == 1, "; ".join(l1))
        if bname == "second_long":                           # COUNT ONE: planted error, clean control (golden VT words)
            sp1 = with_words(spec, sets["golden VT"])
            full1 = render(K.Results(R1, sp1), sp1, bo, pid, figs, one=True)[0]["full"]
            clean = "The publisher masked 1 stratum-month in 1 region-month, 1 contact"
            planted = "The publisher masked 1 stratum-months in 1 region-months, 1 contacts"
            nf0, l0 = C.check_wording(sp1, full1, strata)
            nf1, l1 = C.check_wording(sp1, full1.replace(clean, planted, 1), strata)
            chk("COUNT ONE clean control: the full report of the long table with the words of the golden VT spec and "
                "every count 1 holds the clean sentence and passes", clean in full1 and nf0 == 0, l0[0])
            chk("COUNT ONE planted error: 'The publisher masked 1 stratum-months in 1 region-months, 1 contacts' is found",
                nf1 == 3 and sum(x.strip().startswith("COUNT ONE") for x in l1) == 3, "; ".join(l1[:4]))
    nfl, lay = C.check_sheet_layout(sheet_files)
    nlines = sum(int(m.group(1)) for x in lay for m in [re.search(r"labels and (\d+) lines of text", x)] if m)
    chk(f"layout: {len(sheet_files)} report sheets, every label and every word of the text inside its column and the "
        f"page ({nlines} lines of text)", nfl == 0 and len(lay) == len(sheet_files),
        "; ".join(x.strip() for x in lay if not x.endswith(" 0 outside"))[:600])
    n_ok = sum(ok for _, ok, _ in res)
    for name, ok, d_ in res:
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + d_ if d_ else ''}")
    print(f"wording/test_wording: {n_ok} of {len(res)} checks passed ({len(bases)} bases x {len(sets)} word sets, "
          f"{texts} texts, {total} findings; every count 1: {n_one_texts} texts, {n_one} findings; output in {out})")
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
