"""
The configurations of a specification in a pairwise design (v1.3.0, T1 and T2 of the task of 2026-11-24; additions A1 to
A4 of the review of STOP A, Johan, 2026-11-24).

Why: D1 and D2 of v1.2.0 (the sentences on masked cells and sensitivity analyses of an outcome without masked cells, and
the references to Figure 3c, Table 3 and Table B that the report does not hold) were found by no test, since no test base
had both no masked cell and level standard without example areas. Each came from a pair of configurations. The design
below runs every value of every pair of eight axes in at least one of eight runs, in place of the 384 runs of the full
product:
  level        standard, publication
  examples     with example areas (figures.examples), without
  masked       no masked cell (with the default masking.sensitivity), masked cells (default), masked cells with
               masking.sensitivity: [] (A2)
  outside      units outside the stratum grid declared (outcomes[].outside_grid), none
  periods      one period, several (with a region-month not reported)
  status       preliminary, final (S1)
  breaks       known breaks in the reporting (source.breaks), none (Q3)
  left_out     area-periods left out on the user's decision (exclude_area_periods), none (Q4)
A3: until v1.3.0 the pair "masked cells" x "units outside the grid" stopped by the known defect B4, and no run of the
design had it. From v1.4.0 (B4) an area-period with a masked cell and every one-way margin published holds no unit
outside the grid, so runs 5 and 7 hold the pair (their masked cells and their units outside the grid lie in different
region-months), and each lists those region-months in its data report; one more export puts a masked cell in a
region-month with units outside the grid, and expects the stop and its message (planted error). The pair "one period"
x "left-out area-periods" left an area without units until v1.3.0, and validation refused it; from v1.4.0 (B6) the
area is left out as a whole, run 7 holds the pair, and one more specification checks that leaving out all areas but one
is refused. coverage() checks that the eight runs hold
every other pair.

The data (T2): synthetic monthly exports of the statistical database (tests/synthetic/make_sdb.py), in the layout of the
primary-care export: three index columns (Region, Kön, Ålder), read with the profile socialstyrelsen_sdb itself, which
counts its index columns from the year row (R1); months with units outside the grid, a region-month not reported, and an
outcome label with a digit and no design constant ("Wait over 90 days", D4). The runs at level publication write the
Stata kit, whose rebuild do-file takes the count of index columns that the reader found (A4). Runs 2, 4, 6 and 8 write a
Swedish report sheet beside the English one. settings.B is 200, as in the synthetic tests.

Each run: run_analysis.run() end to end (every check of the run passes, among them check_references() and
check_sensitivity_text() of the full report, v1.3.0), then check_wording() on the full report and the English sheet,
check_wording_sv() on a Swedish sheet, and the statements of the configuration: the status, the breaks, the left-out
area-periods with their reason, Table A with its panel of shares, and the rebuild do-file at level publication.
Planted errors, each on the run whose configuration it needs, with the run itself as the clean control:
  D1  "The specification defines no sensitivity analysis." in a report without masked cells and with the default
      masking.sensitivity, and the Methods sentence of v1.2.0 "The sensitivity analyses (H2, H3, H4, H5, H6) are
      described with Table SI-3.";
  D2  "(Figure 3c)" and "(Table 3)" at level standard without example areas;
  A1  "Table B the national series by month" with one period;
  A2  "allocated or dropped in the sensitivity analyses" with masking.sensitivity: [];
  D3  a number moved within the sentence after the source URL, which is longer than the window of the context
      (the clean control: the run gives no CONTEXT warning for the key after the URL);
  D4  a stray 90 outside the outcome label "Wait over 90 days", on the English and the Swedish sheet.
B5: with one period and masked cells, Table SI-3 shows H5 and H6 once; with several periods both (clean control).
S1 and A6: without status the draft holds a commented line with its question and the log gives DEFAULT; with status
written the log gives USER.
v1.5.0 (task item c; D4 and D5 of the plan): four more runs, design areas and design strata (tests/synthetic/make_one.py)
with four quarters at level publication and with one at level standard, each passing every check of the run, its sheet
inside the page, Questions 2 and 4 not applicable; the handling of the masked cells (H6 in areas, H5 in strata) runs with
four quarters and is recorded as not run, with its reason, with one; at level publication Tables SI-5 and S1, Figure S9
and the Stata kit are written. Two more: design areas with two outcomes and design strata with three on one sheet, measured
by hub/measure_sheet.py with no text block beyond its column. Each of these six runs: check_wording() on the full report
and the English sheet (check_wording_sv() on a Swedish sheet); planted, the caption of Figure S9 of a8b3da5 in design areas
("joins the values of a area"), found by check_wording() (review of STOP B of v1.5.0, F1). With four quarters, the
swatch of the share in the legend of the sheet has the colour of the dots of the panel; planted, the grey swatch of a8b3da5
is found (F3).
v1.6.0 (task item 2.3; D6): every run, whose source is not a published PDF, dates the source "extracted" in the full
report and the data report and "extract of" on the English sheet ("uttag" on the Swedish one), never "downloaded".
v1.6.0 (5.10; n2 of round 2 of the review of STOP B of v1.5.0): the planted check of F1 asserts that it ran: in design
areas at level publication the caption of Figure S9 that it replaces stands in the full report, and the check ran once.
Run: python tests/matrix/test_matrix.py [--out <folder>]
"""
import argparse
import copy
import csv
import itertools
import json
import os
import re
import shutil
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests", "synthetic"))
import make_sdb as M  # noqa: E402
import run_analysis  # noqa: E402
from hub import build_strata, check_report as C, keys as K, spec as specmod  # noqa: E402

FACTORS = {"level": ["standard", "publication"], "examples": ["with", "without"],
           "masked": ["none", "masked", "masked_no_sens"], "outside": ["with", "without"], "periods": ["one", "several"],
           "status": ["preliminary", "final"], "breaks": ["with", "without"], "left_out": ["with", "without"]}
RUNS = [  # a pairwise design (every pair of values in at least one run; v1.4.0: with the pairs of A3 and V15)
    dict(level="publication", examples="with", masked="masked", outside="without", periods="several", status="final", breaks="without", left_out="with"),
    dict(level="standard", examples="without", masked="none", outside="without", periods="one", status="preliminary", breaks="with", left_out="without"),
    dict(level="publication", examples="with", masked="none", outside="with", periods="one", status="preliminary", breaks="without", left_out="without"),
    dict(level="standard", examples="without", masked="none", outside="with", periods="several", status="final", breaks="with", left_out="with"),
    dict(level="standard", examples="with", masked="masked_no_sens", outside="with", periods="several", status="preliminary", breaks="without", left_out="with"),
    dict(level="publication", examples="without", masked="masked_no_sens", outside="without", periods="one", status="final", breaks="with", left_out="without"),
    dict(level="standard", examples="without", masked="masked", outside="with", periods="one", status="preliminary", breaks="without", left_out="with"),
    dict(level="publication", examples="with", masked="masked", outside="without", periods="several", status="preliminary", breaks="with", left_out="without"),
]
SV_RUNS = {2, 4, 6, 8}
# v1.4.0, J5: the mode of the analysis chat and the rules of the request. Not an axis of the pairwise design: a rule
# applies only where its case is in the data (outside_grid with units outside the grid), so that the runs in mode
# exceptions are chosen. Run 4 applies the rule outside_grid, run 6 the rule no_stratum_reaches_minn (minn 1), run 2
# applies none; the other runs have no mode (steps, DEFAULT).
EXCEPTIONS = {
    2: dict(rules={}, applied=[]),
    4: dict(rules={"outside_grid": "declare"},
            applied=[{"rule": "outside_grid", "case": "The published totals of Region B and Region C count contacts that "
                                                      "belong to no stratum."}]),
    6: dict(rules={"no_stratum_reaches_minn": "minn_1"},
            applied=[{"rule": "no_stratum_reaches_minn", "case": "A synthetic case of the tests, in which a stratum is "
                                                                 "below the minimum size in every region."}])}
EXCLUDED_PAIR = lambda r: False              # v1.4.0: no pair is excluded (B4 and B6 of v1.3.0 removed the two exclusions)
SEVERAL, ONE = M.MONTHS[1:5], ["2025-03"]
OUTSIDE = {("Region B", "2025-02"): {"sex": {"0–17": (5, 1), "18–64": (7, 2)}},
           ("Region B", "2025-03"): {"sex": {"65+": (4, 0)}},
           ("Region C", "2025-04"): {"age": {"Kvinnor": (3, 1)}}}
OG = {"meaning": "Contacts whose sex or age group falls outside the published categories, as a data import may leave them.",
      "source": "Synthetic units planted by tests/synthetic/make_sdb.py"}
MASKED = {("Region D", "2025-03", "Män", "0–17"), ("Region E", "2025-02", "Kvinnor", "65+"),
          ("Region D", "2025-05", "Kvinnor", "18–64")}
UNREPORTED = {("Region C", "2025-05")}
URL = "https://github.com/Lund-University-Social-Epidemiology/smaihda-hub/tree/main/tests/synthetic"   # longer than 60
LABEL, LABEL_SV = "Wait over 90 days", "Väntan över 90 dagar"


def coverage():
    """The allowed pairs of values that no run holds."""
    miss = []
    for a, b in itertools.combinations(FACTORS, 2):
        for va, vb in itertools.product(FACTORS[a], FACTORS[b]):
            if EXCLUDED_PAIR({a: va, b: vb}):
                continue
            if not any(r[a] == va and r[b] == vb for r in RUNS):
                miss.append(f"{a}={va} x {b}={vb}")
    return miss


def make_spec(d, i, r):
    """The export and the specification of run i with the configuration r; returns the path of the spec."""
    periods = ONE if r["periods"] == "one" else SEVERAL
    data = os.path.join(d, "export.xlsx")
    M.write_export(data, outside=OUTSIDE if r["outside"] == "with" else None,
                   masked=MASKED if r["masked"] != "none" else (),
                   unreported=UNREPORTED if r["periods"] == "several" else ())
    sv = i in SV_RUNS
    sp = M.spec(data, periods, "socialstyrelsen_sdb", sid=f"SYN-20261124-matrix-{i}", sv=sv, level=r["level"],
                outside_grid=copy.deepcopy(OG) if r["outside"] == "with" else None)
    o = sp["outcomes"][0]
    o["label"] = LABEL                                                                         # T2, D4: no design constant
    if sv:
        o["sv"]["label"] = LABEL_SV
    sp["source"]["url"] = URL                                                                  # D3
    sp["status"] = r["status"]
    if r["examples"] == "without":
        sp["figures"]["examples"] = []
    if r["masked"] == "masked_no_sens":
        sp["masking"]["sensitivity"] = []
    if r["breaks"] == "with":
        sp["source"]["breaks"] = [
            dict(areas="all", first_period=periods[-1], event="The regions began to report to a new national database.",
                 source="An invented note of the hub tests."),
            dict(areas=["Region D", "E"], first_period=periods[0], event="A new record system in these regions.",
                 source="An invented note of the hub tests.")]
        if sv:
            sp["source"]["breaks"][0]["sv"] = {"event": "Regionerna började rapportera till en ny nationell databas."}
            sp["source"]["breaks"][1]["sv"] = {"event": "Ett nytt journalsystem i dessa regioner."}
    if i == 8:                                    # v1.4.0, review of STOP B: rules in mode steps, logged as not applied
        sp["rules"] = {"no_stratum_reaches_minn": "minn_1", "outside_grid": "stop"}
    if i in EXCEPTIONS:                                                  # v1.4.0, J5
        e_ = EXCEPTIONS[i]
        sp.update(mode="exceptions", rules=dict(e_["rules"]), rules_applied=copy.deepcopy(e_["applied"]))
        sp["units"]["person"] = False if i == 4 else True                # the request answers the unit in advance
        if "no_stratum_reaches_minn" in e_["rules"]:
            sp.setdefault("settings", {})["minn"] = 1
    if r["left_out"] == "with":
        if r["periods"] == "one":                                    # v1.4.0, B6: an area left out as a whole
            x = dict(area="Region F", period="all", reason="The publisher reports that the figures of the region are wrong.",
                     source="An invented answer of the publisher, in the tests.")
        else:
            x = dict(area="Region B", period="2025-04",
                     reason="The publisher reports that the figures of the month are wrong.",
                     source="An invented answer of the publisher, in the tests.")
        if sv:
            x["sv"] = {"reason": "Utgivaren meddelar att månadens siffror är fel."}
        sp["exclude_area_periods"] = [x]
    p = M.write_spec(sp, os.path.join(d, "spec.yaml"))
    if r["outside"] == "with":                                         # n and cases from the draft of stage 1, as the guide says
        ra = sp.pop("rules_applied", None)                             # J5: the chat applies the rule after stage 1 shows it
        p = M.write_spec(sp, p)
        _, res, files = run_analysis.stage1(p, os.path.join(d, "stage1"))
        with open(files["spec_draft"], encoding="utf-8") as f:
            draft = yaml.safe_load(f)
        sp["outcomes"][0]["outside_grid"] = draft["outcomes"][0]["outside_grid"]
        if ra is not None:
            sp["rules_applied"] = ra
        M.write_spec(sp, p)
    return p


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def sheet_text(h):
    import html
    h = re.sub(r"<svg\b.*?</svg>", " ", h, flags=re.S)
    h = re.sub(r"<style>.*?</style>", " ", h, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).replace(" ", " ")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="matrix_")
    os.makedirs(out, exist_ok=True)
    res_ = []

    def chk(name, ok, det=""):
        res_.append((name, bool(ok), det))
        print(("PASS " if ok else "FAIL ") + name + (f": {det}" if det and not ok else ""), flush=True)

    miss = coverage()
    chk("design: every pair of values of the eight axes is in at least one of the 8 runs (from v1.4.0, masked cells x "
        "units outside the grid, B4, and one period x left-out area-periods, B6, among them)",
        not miss and not any(EXCLUDED_PAIR(r) for r in RUNS), "; ".join(miss))

    runs = {}
    for i, r in enumerate(RUNS, 1):
        d = os.path.join(out, f"run{i}")
        shutil.rmtree(d, ignore_errors=True)                       # a lock of an earlier run of the test would stop it
        os.makedirs(d, exist_ok=True)
        conf = ", ".join(f"{k} {v}" for k, v in r.items()) + (", Swedish sheet" if i in SV_RUNS else "")
        try:
            sp_path = make_spec(d, i, r)
            run_analysis.run(sp_path, os.path.join(d, "out"), pdf=False, package=(i == 1), skip_manifest=True)
            ok, det = True, ""
        except Exception as e:                                                         # noqa: BLE001
            ok, det = False, f"{type(e).__name__}: {e}"
        chk(f"run {i} ({conf}): end to end, every check of the run passed, among them the references and the sentences "
            f"on the sensitivity analyses of the full report", ok, det)
        if ok:
            runs[i] = (r, sp_path, os.path.join(d, "out"))

    for i, (r, sp_path, o) in runs.items():
        spec = specmod.load(sp_path)
        pid = spec["id"]
        full = read(os.path.join(o, f"{pid}_full_report.md"))
        sheet_en = read(os.path.join(o, f"{pid}_report_sheet{'_en' if i in SV_RUNS else ''}.html"))
        st_en = sheet_text(sheet_en)
        R = K.Results(json.loads(read(os.path.join(o, f"{pid}_results_locked.json"))), spec)
        aside = specmod.quoted_spans(spec)              # the texts of the spec, written by the user, are not generated
        strata = list(R.words.values())
        wr = [C.check_wording(spec, full, strata, aside), C.check_wording(spec, st_en, strata, aside)]
        if i in SV_RUNS:
            sv_strata = list(K.stratum_texts(spec, "sv")[1].values())
            wr.append(C.check_wording_sv(spec, sheet_text(read(os.path.join(o, f"{pid}_report_sheet.html"))), sv_strata, aside))
        nf = sum(n for n, _ in wr)
        chk(f"run {i}: the wording of the full report and the sheets (check_wording, check_wording_sv)", nf == 0,
            "; ".join(x for _, ls in wr for x in ls if not x.startswith("wording"))[:600])
        dr_ = read(os.path.join(o, f"{pid}_data_report.md"))                                # v1.6.0, 2.3 (D6)
        sv_ = sheet_text(read(os.path.join(o, f"{pid}_report_sheet.html"))) if i in SV_RUNS else ""
        chk(f"run {i}: a source that is not a published PDF is dated 'extracted' in the full report, the data report and "
            f"the sheet ('uttag' on the Swedish sheet), never 'downloaded' (D6)",
            ", extracted " in re.sub(r"\s+", " ", full) and ", extracted " in dr_ and "extract of" in st_en
            and "downloaded" not in full + dr_ + st_en and (i not in SV_RUNS or ("uttag den" in sv_ and "hämtad" not in sv_)))
        st = []
        pre = r["status"] == "preliminary"
        st.append(("status in the Analysis summary", f"Status: {r['status']}." in full))
        st.append(("status on the English sheet", ("Preliminary analysis." in st_en) == pre))
        if i in SV_RUNS:
            st.append(("status on the Swedish sheet",
                       ("Preliminär analys." in sheet_text(read(os.path.join(o, f"{pid}_report_sheet.html")))) == pre))
        st.append(("breaks in the full report and on the sheet",
                   (("Known breaks in the reporting of the source" in full) and ("Known breaks in the reporting:" in st_en))
                   == (r["breaks"] == "with")))
        lo = r["left_out"] == "with"
        st.append(("left-out area-periods in the Analysis summary, Data and strata, Table A and the sheet",
                   (full.count("Left out on the decision of the user:") >= 2 and "| left out |" in full.replace("left out |", "left out |")
                    and "The publisher reports that the figures of the " in st_en) == lo))
        st.append(("Table A with its panel of the share of long waits", "*Share of long waits (%)*" in full))
        log_ = read(os.path.join(o, f"{pid}_analysis_log.md"))                                    # v1.4.0, J5
        exc = i in EXCEPTIONS
        st.append(("the mode in the analysis log", ("| Mode | stop at exceptions (USER) |" in log_) if exc
                   else ("| Mode | stop at each step (DEFAULT) |" in log_)))
        st.append(("the rules of the request in mode steps logged as not applied (run 8), and no rule row in the other "
                   "runs in mode steps", ("| Rules of the request | no_stratum_reaches_minn minn_1, outside_grid stop "
                                          "(USER), not applied (mode steps) |" in log_) if i == 8
                   else (exc or "| Rules of the request |" not in log_)))
        na = len(EXCEPTIONS[i]["applied"]) if exc else 0
        st.append(("each rule of the request applied, in Data and strata and in the analysis log",
                   re.sub(r"\s+", " ", full).count(C.RULE_SENTENCE) == na and log_.count("| Rule of the request applied |") == na
                   and all(x["case"] in re.sub(r"\s+", " ", full) for x in (EXCEPTIONS[i]["applied"] if exc else []))))
        dr = read(os.path.join(o, f"{pid}_data_report.md"))                                       # v1.4.0, B27
        u_ = spec["units"]
        st.append(("the words of the reports in the data report, with a Swedish column for a Swedish sheet",
                   "## Words of the reports" in dr and f"| The unit of the counts | {u_['singular']}, {u_['plural']} |" in dr
                   and (("| Words | English | Swedish |" in dr and f"{u_['sv']['singular']}, {u_['sv']['plural']} |" in dr)
                        if i in SV_RUNS else "| Words | English |\n" in dr)
                   and f"| Counts of persons (units.person) | {'yes' if specmod.unit_is_person(spec) else 'no'} |" in dr))
        rr = read(run_analysis.registry_row(spec, o)).splitlines()
        st.append(("the registry row in thirteen columns, with the mode and the review Pending",
                   len(rr) == 3 and rr[0].count("|") == 14 and rr[2].count("|") == 14 and rr[2].endswith(
                       f"| {'Stop at exceptions' if exc else 'Stop at each step'} | Pending |")))
        if r["level"] == "publication":
            kit = os.path.join(o, f"{pid}_stata_kit", f"{pid}_rebuild_check.do")
            st.append(("the rebuild do-file of the Stata kit with the index columns of the reader (A4)", os.path.exists(kit)))
        bad = [n for n, ok in st if not ok]
        chk(f"run {i}: the statements of its configuration ({', '.join(n for n, _ in st)})", not bad, "; ".join(bad))
        # D3: no CONTEXT warning for a key after the source URL (clean control)
        with open(os.path.join(o, f"{pid}_keys.csv"), encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        _, lines = C.check(R, spec, full, rows)
        ctxw = [x for x in lines if x.strip().startswith("CONTEXT")]
        chk(f"run {i}: D3, no CONTEXT warning in the full report, whose source URL is longer than the window of the "
            f"context (clean control)", not ctxw, "; ".join(ctxw[:3]))
        runs[i] = (r, sp_path, o, spec, full, R, rows, sheet_en)

    # ---- planted errors ---------------------------------------------------------------------------------------------
    def pick(**kw):
        return next((i for i, v in runs.items() if all(v[0][k] == x for k, x in kw.items())), None)
    i = pick(masked="none", level="standard", examples="without")
    if i:
        r, sp_path, o, spec, full, R, rows, sheet_en = runs[i]
        clean = (C.check_sensitivity_text(R, spec, full)[0], C.check_references(full)[0])
        bad1 = full.replace("## Sensitivity analyses\n\n", "## Sensitivity analyses\n\nThe specification defines no "
                                                            "sensitivity analysis.\n\n", 1)
        bad2 = re.sub(r"Masked cells\. [^\n]*", "Masked cells. The main analysis is complete case: the masked "
                      "stratum-months are left out. The sensitivity analyses (H2, H3, H4, H5, H6) are described with Table "
                      "SI-3.", full, count=1)
        f1, f2 = C.check_sensitivity_text(R, spec, bad1)[0], C.check_references(bad2)[0]
        chk(f"planted D1 (run {i}, no masked cell, default masking.sensitivity): 'defines no sensitivity analysis' and the "
            f"Methods sentence of v1.2.0 with Table SI-3 are found; the run itself is clean",
            clean == (0, 0) and f1 >= 1 and f2 >= 1 and C.check_sensitivity_text(R, spec, bad2)[0] >= 1, f"{clean} {f1} {f2}")
        bad3 = full.replace("The stratum ARD modification components summarise",
                            "The stratum ARD modification components (Figure 3c) summarise", 1)
        bad3 = re.sub(r"(of the variance of the modification components)\.", r"\1 (Table 3).", bad3, count=1)
        if "(Table 3)" not in bad3:
            bad3 = bad3.replace("No expected share is negative", "No expected share is negative (Table 3)", 1)
        f3, l3 = C.check_references(bad3)
        chk(f"planted D2 (run {i}, level standard, no example areas): '(Figure 3c)' and '(Table 3)' are found", f3 >= 2,
            "; ".join(l3[:3]))
    else:
        chk("planted D1 and D2: a run with no masked cell at level standard without example areas", False, "no such run")
    i = pick(periods="one")
    r, sp_path, o, spec, full, R, rows, sheet_en = runs[i]
    bad = full.replace("Table A the contacts by region and month.", "Table A the contacts by region and month and Table B "
                       "the national series by month.", 1)
    fb, lb = C.check_references(bad)
    chk(f"planted A1 (run {i}, one period): 'Table B the national series by month' is found", bad != full and fb >= 1,
        "; ".join(lb[:2]))
    i = pick(masked="masked_no_sens")
    r, sp_path, o, spec, full, R, rows, sheet_en = runs[i]
    bad = full.replace("(complete case), and no sensitivity analysis of the masked cells was run.",
                       "(complete case) and allocated or dropped in the sensitivity analyses.")
    fa = C.check_sensitivity_text(R, spec, bad)[0]
    chk(f"planted A2 (run {i}, masked cells, masking.sensitivity []): the sentence of v1.2.0 'allocated or dropped in the "
        f"sensitivity analyses' is found; the run itself is clean", bad != full and fa >= 1 and
        C.check_sensitivity_text(R, spec, full)[0] == 0)
    # J5 (C29): the sentence of a rule applied removed, and one written in a run that applies none
    if 4 in runs and 2 in runs:
        r, sp_path, o, spec, full, R, rows, sheet_en = runs[4]
        log4 = [tuple(c.strip() for c in ln.strip("|").split("|")) for ln in read(os.path.join(o, f"{spec['id']}_analysis_log.md")).splitlines()
                if ln.startswith("| Stage")]
        clean4 = C.check_rules_applied(spec, full, log4)[0]
        cut = re.sub(re.escape(C.RULE_SENTENCE) + r"[^\n]*?The case: [^\n]*?stratum\.", "", full, count=1)
        f_cut = C.check_rules_applied(spec, cut, log4)[0]
        f_log = C.check_rules_applied(spec, full, [x for x in log4 if x[1] != "Rule of the request applied"])[0]
        r2, _, o2, spec2, full2, *_ = runs[2]
        extra = full2.replace("## Methods", C.RULE_SENTENCE + ", the minimum stratum size of the engine was set to minn = "
                              "1. The case: none.\n\n## Methods", 1)
        clean2, f_extra = C.check_rules_applied(spec2, full2)[0], C.check_rules_applied(spec2, extra)[0]
        chk("planted J5 (C29, runs 4 and 2): the sentence of the rule applied removed from the full report, its row removed "
            "from the analysis log, and a sentence of a rule written where the specification records none, are each found; "
            "the runs themselves are clean", (clean4, clean2) == (0, 0) and cut != full and min(f_cut, f_log, f_extra) >= 1
            and extra != full2, f"{clean4} {clean2} {f_cut} {f_log} {f_extra}")
    else:
        chk("planted J5: runs 2 and 4 in mode exceptions", False, "a run failed")
    # D3: a passage whose key follows a URL longer than the window of the context: clean, and with the date moved
    i = 1
    r, sp_path, o, spec, full, R, rows, sheet_en = runs[i]
    from hub import write_with_keys as W
    src = (f"Source: a dataset, {URL}, extracted {{build.extract_date|date}}. The share was "
           f"{{wt.prevalence|1%}} in all.")
    txt, prow = W.render_passage(R, src, "D3")
    _, lc = C.check(R, spec, txt, prow)
    date = R.render("build.extract_date", "date")[0]
    moved = txt.replace(f"extracted {date}. The share was", f"extracted. The share was {date},")
    _, lm = C.check(R, spec, moved, prow)
    cw = lambda ls: [x for x in ls if x.strip().startswith("CONTEXT build.extract_date")]
    chk("D3: a key after a source URL longer than the window of the context gives no CONTEXT warning (clean control), "
        "and the date moved within the passage gives it (planted)", not cw(lc) and cw(lm), "; ".join(cw(lc) + cw(lm)))
    # D4: a stray 90 outside the label, on the English and the Swedish sheet
    for i in [x for x in (1, 2) if x in runs]:
        r, sp_path, o, spec, full, R, rows, sheet_en = runs[i]
        pid = spec["id"]
        for lang, name in (("en", f"{pid}_report_sheet{'_en' if i in SV_RUNS else ''}"), ("sv", f"{pid}_report_sheet")):
            if lang == "sv" and i not in SV_RUNS:
                continue
            h = read(os.path.join(o, f"{name}.html"))
            kp = os.path.join(o, f"{name}_keys.csv")
            fc, _ = C.check_sheet(R, spec, [os.path.join(o, f"{name}.html")], kp, lang=lang)
            p_bad = os.path.join(o, f"{name}_planted.html")
            word = "Data:" if lang == "en" else "Data:"
            with open(p_bad, "w", encoding="utf-8") as f:
                f.write(h.replace(word, f"{word} 90", 1))
            fp, lp = C.check_sheet(R, spec, [p_bad], kp, lang=lang)
            chk(f"planted D4 (run {i}, {'English' if lang == 'en' else 'Swedish'} sheet): the label '"
                f"{LABEL if lang == 'en' else LABEL_SV}' passes without a design constant, and a stray 90 outside it is "
                f"found", fc == 0 and fp >= 1 and any("'90'" in x for x in lp), f"clean {fc}, planted {fp}")
    # A3 and B4 (v1.4.0): masked cells beside units outside the grid run where the masked region-month has every one-way
    # margin (runs 5 and 7, clean control), and stop where the masked cell lies in a region-month with units outside the
    # grid (planted error)
    both = [i for i, (r, *_) in runs.items() if r["masked"] != "none" and r["outside"] == "with"]
    dr_ok = [i for i in both if "whose one-way margins are all published" in
             read(os.path.join(runs[i][2], f"{runs[i][3]['id']}_data_report.md"))]
    chk(f"B4: the runs {both} with masked cells and units outside the grid run with every check passed, and their data "
        f"reports list the region-months with masked cells whose one-way margins are all published",
        len(both) == 2 and dr_ok == both, str(dr_ok))
    d = os.path.join(out, "a3")
    os.makedirs(d, exist_ok=True)
    data = os.path.join(d, "export.xlsx")
    M.write_export(data, outside=OUTSIDE, masked=MASKED | {("Region B", "2025-02", "Kvinnor", "65+")})
    sp = M.spec(data, SEVERAL, "socialstyrelsen_sdb", sid="SYN-20261124-matrix-a3", sv=False, outside_grid=copy.deepcopy(OG))
    p = M.write_spec(sp, os.path.join(d, "spec.yaml"))
    try:
        _, _, res = build_strata.load_and_build(p)
        stop = "; ".join(res["stop"])
    except Exception as e:                                                             # noqa: BLE001
        stop = str(e)
    chk("A3, B4 planted error: a masked cell in a region-month with units outside the grid stops with the message that the "
        "masked units and the units outside the grid cannot be told apart, and names the condition of the one-way margins",
        "cannot be told apart" in stop and "Region B 2025-02" in stop and "every one-way margin" in stop, stop[:300])

    # B5: with one period, Table SI-3 shows H5 and H6 once; with several periods both rows (clean control)
    def si3(i):
        full = runs[i][4]
        m = re.search(r"\*\*Table SI-3\..*?(?=\n\n\*\*|\n\n!\[|\Z)", full, re.S)
        t = m.group(0) if m else ""
        return (len(re.findall(r"^\| [^|]+ \| H5 ", t, re.M)), len(re.findall(r"^\| [^|]+ \| H6 ", t, re.M)),
                "the same as H6 with a single" in t)
    i1, i2 = pick(periods="one", masked="masked"), pick(periods="several", masked="masked")
    a1, a2 = si3(i1), si3(i2)
    chk(f"B5: with one period (run {i1}) Table SI-3 shows the row of H5, named as the same as H6, and no row of H6; with "
        f"several periods (run {i2}) both rows (clean control)", a1 == (1, 0, True) and a2 == (1, 1, False), f"{a1} {a2}")

    # S1 and A6 (review of STOP V): the draft writes the status as a commented line, and the log gives USER only where the
    # specification holds the field (a run in mode steps; v1.4.0: run 2 is in mode exceptions)
    i = 8
    r, sp_path, o, spec, full, R, rows, sheet_en = runs[i]
    log_user = read(os.path.join(o, f"{spec['id']}_analysis_log.md"))
    with open(sp_path, encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    raw.pop("status")
    d = os.path.join(out, "status_default")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    shutil.copy(os.path.join(os.path.dirname(sp_path), "export.xlsx"), os.path.join(d, "export.xlsx"))
    p0 = M.write_spec(raw, os.path.join(d, "spec.yaml"))
    _, _, files = run_analysis.stage1(p0, os.path.join(d, "stage1"))
    dr = read(files["spec_draft"])
    run_analysis.run(p0, os.path.join(d, "out"), pdf=False, package=False, skip_manifest=True)
    log_def = read(os.path.join(d, "out", f"{spec['id']}_analysis_log.md"))
    chk("S1 and A6: without status, the draft of stage 1 holds it as a commented line with its question and not as a "
        "field, and the analysis log records the default as DEFAULT; with status written, the log records USER",
        "\n# status: final   # QUESTION" in dr and "status" not in (yaml.safe_load(dr) or {})
        and "| Stage 1 | Status | final (DEFAULT) |" in log_def and f"| Stage 1 | Status | {r['status']} (USER) |" in log_user)
    # J5: in mode exceptions the run refuses a specification without the status, or without units.person, before it
    # locks anything (run 2 is the clean control)
    with open(runs[2][1], encoding="utf-8") as f:
        raw2 = yaml.safe_load(f)
    msgs = []
    for drop in ("status", "person"):
        x = copy.deepcopy(raw2)
        (x if drop == "status" else x["units"]).pop(drop)
        dd = os.path.join(out, f"exceptions_no_{drop}")
        shutil.rmtree(dd, ignore_errors=True)
        os.makedirs(dd)
        shutil.copy(os.path.join(os.path.dirname(runs[2][1]), "export.xlsx"), os.path.join(dd, "export.xlsx"))
        px = M.write_spec(x, os.path.join(dd, "spec.yaml"))
        try:
            run_analysis.run(px, os.path.join(dd, "out"), pdf=False, package=False, skip_manifest=True)
            msgs.append("")
        except run_analysis.RunError as e:
            msgs.append(str(e) if not os.path.exists(specmod.lock_path(px, os.path.join(dd, "out"))) else "locked")
    chk("planted J5: in mode exceptions a specification without the status, and one without units.person, is refused "
        "before it is locked, with its question; run 2, with both, is the clean control",
        2 in runs and "status. Question for the user: is the analysis preliminary or final?" in msgs[0]
        and "units.person. Question for the user: is the unit of the counts a person?" in msgs[1], " / ".join(msgs)[:300])

    # V15 and B6 (v1.4.0): with one period an area-period left out leaves its area out as a whole (run 7); leaving out
    # all areas but one is refused with its question
    sp = M.spec(data, ONE, "socialstyrelsen_sdb", sid="SYN-20261124-matrix-v15", sv=False)
    sp["figures"]["examples"] = []
    sp["exclude_area_periods"] = [dict(area=a, period=ONE[0], reason="A reason.", source="A source.")
                                  for a in ("B", "C", "D", "E", "F")]
    try:
        specmod.validate(specmod.with_defaults(sp), d)
        msg = ""
    except specmod.SpecError as e:
        msg = str(e)
    i7 = pick(periods="one", left_out="with")
    full7 = runs[i7][4] if i7 else ""
    chk(f"B6: with one period, an area left out (run {i7}) runs end to end, and the full report names it with its reason; "
        f"leaving out five of the six areas is refused, since one area would remain",
        bool(i7) and "Left out on the decision of the user: Region F" in full7 and "1 area remains" in msg, msg[:200])

    # v1.5.0 (task item c; D4 and D5): runs of both designs with one grouping, with several periods and with one, end to
    # end with every check of the run (the full report, the figures, the report sheet with its layout and the sentences
    # of Questions 2 and 4); with one period the handling of the masked cells is not run, and the output says why
    sys.path.insert(0, os.path.join(ROOT, "tests", "synthetic"))
    import make_one  # noqa: E402

    def legend_colour(h):
        """(ok, detail): the first swatch of the legend of a sheet of one grouping (the share with its interval) is filled
        with the one colour of the dots of the panels."""
        i, j = h.find("<div class='pns'>"), h.find("<div class='legend'>")
        dots = set(re.findall(r'<circle[^>]*fill="(#[0-9a-f]{6})"', h[i:j]))
        m = re.search(r'<circle[^>]*fill="(#[0-9a-f]{6})"', h[j:])
        sw_ = m.group(1) if m else None
        return len(dots) == 1 and sw_ in dots, f"panel {sorted(dots)}, legend {sw_}"

    f1_ran = []

    def one_wording(sx, o, what, full):
        """The review of STOP B of v1.5.0, F1: check_wording() on the full report and the English sheet of each run of one
        grouping (check_wording_sv() on a Swedish sheet), with the sentence of a8b3da5 planted in the caption of Figure S9
        of design areas at level publication."""
        R1 = K.Results(json.loads(read(os.path.join(o, f"{sx['id']}_results_locked.json"))), sx)
        aside = specmod.quoted_spans(sx)
        strata = list(R1.words.values())
        sv = sx.get("report_language") == "sv"
        en_sheet = os.path.join(o, f"{sx['id']}_report_sheet{'_en' if sv else ''}.html")
        def st(h):           # the letters of the footnotes (<sup>) left out, as in tests/planted_errors
            return sheet_text(re.sub(r"<sup>.*?</sup>", " ", h, flags=re.S))
        wr = [C.check_wording(sx, full, strata, aside), C.check_wording(sx, st(read(en_sheet)), strata, aside)]
        if sv:
            sv_strata = list(K.stratum_texts(sx, "sv")[1].values())
            wr.append(C.check_wording_sv(sx, st(read(os.path.join(o, f"{sx['id']}_report_sheet.html"))), sv_strata, aside))
        nf = sum(n for n, _ in wr)
        chk(f"{what}: the wording of the full report and the sheets (check_wording, check_wording_sv)", nf == 0,
            "; ".join(x for _, ls in wr for x in ls if not x.startswith("wording"))[:600])
        new = f"joins the observed share and the shrunken prediction of the same {specmod.group_words(sx)[0]}."
        if sx["design"] == "areas" and sx.get("level") == "publication":
            # v1.6.0 (5.10; n2 of round 2 of the review of STOP B of v1.5.0): the planted check must run where the
            # caption stands, so that a changed caption fails here instead of leaving the check out
            chk(f"{what}: the caption of Figure S9 that the planted check of F1 replaces stands in the full report",
                new in full, "the caption was not found, so the planted check of F1 would not run")
            f1_ran.append(new in full)
        if sx["design"] == "areas" and new in full:
            G = specmod.group_words(sx)[0]
            n_p, ls = C.check_wording(sx, full.replace(new, f"joins the values of a {G}.", 1), strata, aside)
            chk(f"{what}: the caption of Figure S9 of a8b3da5 ('joins the values of a {G}'), planted, is found by "
                f"check_wording() (ARTICLE)", n_p == 1 and any("ARTICLE" in x for x in ls), "; ".join(ls)[:300])
    one = make_one.write(os.path.join(out, "one_grouping"), ["one_areas", "one_strata"])
    for name, sp1 in one.items():
        for periods in ("several", "one"):
            x = yaml.safe_load(open(sp1, encoding="utf-8"))
            if periods == "one":
                x["period"]["periods"] = ["2026-Q3"]
                x["id"] += "-q3"
            else:                    # level publication: Tables SI-5 and S1, Figure S9, the random effects and the Stata kit
                x["level"] = "publication"
            dd = os.path.join(out, "one_grouping", f"{name}_{periods}")
            shutil.rmtree(dd, ignore_errors=True)
            os.makedirs(dd)
            shutil.copy(os.path.join(os.path.dirname(sp1), x["source"]["files"][0]["path"]), dd)
            px = M.write_spec(x, os.path.join(dd, "spec.yaml"))
            try:
                run_analysis.run(px, os.path.join(dd, "out"), pdf=False, package=False, skip_manifest=True)
                sx = specmod.load(px)
                sh = read(os.path.join(dd, "out", f"{sx['id']}_report_sheet.html"))
                full = read(os.path.join(dd, "out", f"{sx['id']}_full_report.md"))
                sens = json.load(open(os.path.join(dd, "out", f"{sx['id']}_sensitivity.json"), encoding="utf-8"))
                h = "H6" if name == "one_areas" else "H5"
                ran = [v["tag"] for v in sens["outcomes"]["ev"]["versions"]]
                nr = [v["tag"] for v in sens["outcomes"]["ev"]["not_run"]]
                fl = C.check_sheet_layout([os.path.join(dd, "out", f"{sx['id']}_report_sheet.html")], required=False)[0]
                ok = ((h in ran) if periods == "several" else (h in nr and h not in ran)) and fl == 0 \
                    and sh.count(C.NOT_APPLICABLE["en"]) == 2 and full.count(C.NOT_APPLICABLE["en"]) >= 2
                pub = periods == "several"
                if pub:              # the tables and the figure of level publication, and the Stata kit
                    ok = ok and all(t in full for t in ("Table SI-5.", "Table S1 (S4 Text).", "figS9")) \
                        and os.path.isdir(os.path.join(dd, "out", f"{sx['id']}_stata_kit"))
                one_wording(sx, os.path.join(dd, "out"), f"design {sx['design']}, {periods} "
                            f"period{'s' if periods == 'several' else ''}, level {sx['level']}", full)
                if periods == "several":     # the review of STOP B of v1.5.0, F3: the legend in the colour of the panel
                    lc = legend_colour(sh)
                    planted = re.sub(r"(<div class='legend'><span class='li'><svg[^>]*>.*?<circle[^>]*fill=\")#[0-9a-f]{6}",
                                     r"\g<1>#555a63", sh, count=1, flags=re.S)
                    chk(f"design {sx['design']}: the swatch of the share in the legend of the sheet has the colour of the "
                        f"dots of the panel; planted, the grey swatch of a8b3da5 is found", lc[0] and not legend_colour(planted)[0],
                        lc[1])
                chk(f"design {sx['design']}, {periods} period{'s' if periods == 'several' else ''}, level "
                    f"{sx['level']}: the run passes every check, the sheet lies inside its page, Questions 2 and 4 are not "
                    f"applicable, {h} is {'run' if periods == 'several' else 'not run, with its reason'}"
                    + (", and Tables SI-5 and S1, Figure S9 and the Stata kit are written" if pub else ""),
                    ok, f"{ran} {nr} {fl}")
            except Exception as e:                                   # noqa: BLE001
                chk(f"design {name}, {periods} periods: the run passes every check", False, str(e)[:300])

    chk("v1.6.0 (5.10, n2): the planted check of F1 (the caption of Figure S9 in design areas at level publication) ran",
        f1_ran == [True], f"{f1_ran}")

    # v1.5.0: the sheets of one grouping with two and three outcomes, measured by hub/measure_sheet.py (build prompt: a change
    # of the report sheet is measured on the sheets with two or three outcomes)
    from hub import measure_sheet
    for name, k_ in (("one_areas", 2), ("one_strata", 3)):
        x = yaml.safe_load(open(one[name], encoding="utf-8"))
        o0 = x["outcomes"][0]
        x["outcomes"] = [dict(o0, alias=f"e{'abc'[i]}", label=f"Event {'ABC'[i]}") for i in range(k_)]
        x.pop("report", None)
        x["report"] = {}
        x["id"] += f"-{k_}out"
        dd = os.path.join(out, "one_grouping", f"{name}_{k_}_outcomes")
        shutil.rmtree(dd, ignore_errors=True)
        os.makedirs(dd)
        shutil.copy(os.path.join(os.path.dirname(one[name]), x["source"]["files"][0]["path"]), dd)
        px = M.write_spec(x, os.path.join(dd, "spec.yaml"))
        try:
            run_analysis.run(px, os.path.join(dd, "out"), pdf=False, package=False, skip_manifest=True)
            n_m, l_m = measure_sheet.measure([os.path.join(dd, "out", f"{x['id']}_report_sheet.html")])
            chk(f"design {x['design']}, {k_} outcomes on one sheet: the run passes every check, and hub.measure_sheet finds "
                f"no text block beyond its column", n_m == 0, "; ".join(l_m[:3]))
            sx = specmod.load(px)
            one_wording(sx, os.path.join(dd, "out"), f"design {x['design']}, {k_} outcomes",
                        read(os.path.join(dd, "out", f"{x['id']}_full_report.md")))
        except Exception as e:                                       # noqa: BLE001
            chk(f"design {x['design']}, {k_} outcomes on one sheet: the run passes every check", False, str(e)[:300])

    npass = sum(ok for _, ok, _ in res_)
    print(f"matrix/test_matrix: {npass} of {len(res_)} checks passed (14 runs; output in {out})")
    return 0 if npass == len(res_) else 1


if __name__ == "__main__":
    sys.exit(main())
