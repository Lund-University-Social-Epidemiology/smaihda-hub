"""
Test of decision D15 (v1.5.0; Johan, 2026-12-06): the analysed case formed as the complement of the published count
(outcomes[].case_from: complement, hub/spec.py V27, hub/ingest.py complement(), hub/build_strata.py B30).

Planted errors: a complement without a denominator, a complement whose case is the denominator, a case_from that is not
published or complement, a complement whose count is not among source.measures, a published share where a higher share is
better without the complement (the message of V2 names case_from: complement), and a count larger than its denominator
(the reading stops and names the row).
Clean controls:
  - the synthetic long table of tests/synthetic/ (two_level, masked cells, an area-quarter not reported, published
    margins) read with the favourable count and case_from complement equals the same table with the unfavourable count
    published: the stratum table, the stratum-period rows, the published margins, the missing-data pattern, the masked
    units, the reconciliation with the published totals, and the tables of the masking handlings H2 to H6;
  - the export of Socialstyrelsen's statistical database of the golden VT case (masked cells), read with the waits within
    90 days and case_from complement, equals it with the published waits over 90 days; the stratum table of the golden
    Malmö case with a column of non-cases and case_from complement equals it with its cases;
  - the synthetic microdata with the favourable value and case_from complement equal the microdata with the unfavourable
    value named in case_values, survey-weight sums included;
  - the BMJ tables (tests/golden/pdf/specs/), read from the PDF and analysed as no use of statins, give in each row of the
    stratum table the denominator minus the printed count and reconcile with the printed total; the BMC tables, as
    published, give the printed count; the data report of a complement shows the published count, the denominator and the
    analysed case, and says that the analysed case is the complement of the published indicator;
  - requirement 5: with the pinned engine on BMJ Table 2, the VPC, the corrected VPC*, coAUC and coAUC* and their
    bootstrap intervals are equal for the published share and its complement, and the groups flagged at the overall share
    in Question 6 differ.
  - v1.6.0 (task item 2.2; #9 g, G7, R10): the national series of the data report heads the column that holds the
    complement "Complement of the published count", and a published count keeps "Published cases"; planted, the heading
    of v1.5.0 for the complement is found.
Run: python tests/unit/test_complement.py [--out <folder>]
"""
import argparse
import copy
import csv
import hashlib
import io
import os
import shutil
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
from hub import build_strata, ingest, pdf_table as PT, run_engine, sensitivity, spec as specmod  # noqa: E402

SYN = os.path.join(ROOT, "tests", "synthetic")
GPDF = os.path.join(ROOT, "tests", "golden", "pdf")
res = []


def chk(name, ok, detail=""):
    res.append((name, bool(ok), detail))


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def write_spec(s, path):
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(s, f, sort_keys=False, allow_unicode=True)
    return path


def refused(name, s, tmp, must):
    try:
        specmod.load(write_spec(s, os.path.join(tmp, "spec.yaml")))
        chk(f"PLANTED {name}: refused", False, "loaded")
    except specmod.SpecError as e:
        chk(f"PLANTED {name}: refused, with {must!r}", must in str(e), str(e)[:300])


def layout_pdf(name, work):
    """The work folder of a golden PDF spec: the PDF in input/, the table profile, the CSV and the record of the
    extraction, and the spec (as tests/golden/pdf/test_auc.py lays it out)."""
    os.makedirs(os.path.join(work, "input"), exist_ok=True)
    s = yaml.safe_load(open(os.path.join(GPDF, "specs", name + ".yaml"), encoding="utf-8"))
    pdf = os.path.join(work, "input", os.path.basename(s["source"]["pdf_table"]["pdf"]))
    shutil.copy2(os.path.join(GPDF, "input", os.path.basename(pdf)), pdf)
    shutil.copy2(os.path.join(GPDF, name + ".yaml"), os.path.join(work, name + ".yaml"))
    PT.extract(pdf, os.path.join(work, name + ".yaml"), work, stem=name)
    sp = os.path.join(work, "spec.yaml")
    shutil.copy2(os.path.join(GPDF, "specs", name + ".yaml"), sp)
    return sp


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="complement_")
    os.makedirs(out, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="complement_spec_")

    # ---- 1. the specification (V27, V2) -----------------------------------------------------------------------------
    long0 = yaml.safe_load(open(os.path.join(SYN, "second_long.yaml"), encoding="utf-8"))
    long0["source"]["files"][0]["path"] = os.path.join(SYN, "data", "second_long.csv")

    def variant(change):
        s = copy.deepcopy(long0)
        change(s["outcomes"][0], s)
        return s
    refused("a complement without a denominator", variant(lambda o, s: (o.update(case_from="complement"), o.pop("denominator"))),
            tmp, "case_from complement needs outcomes[].denominator")
    refused("a complement whose case is the denominator", variant(lambda o, s: o.update(case_from="complement", case="total")),
            tmp, "would analyse nothing")
    refused("a case_from that is not published or complement", variant(lambda o, s: o.update(case_from="inverse")),
            tmp, "must be published")
    refused("a complement whose count is not in source.measures", variant(lambda o, s: o.update(case_from="complement", case="fav")),
            tmp, "among source.measures")
    refused("a share where a higher share is better, without the complement", variant(lambda o, s: o.update(higher_is_worse=False)),
            tmp, "case_from: complement")
    try:
        sp = specmod.load(write_spec(variant(lambda o, s: o.update(case_from="published")), os.path.join(tmp, "spec.yaml")))
        chk("clean control: case_from published, written out, loads and reads the published count",
            specmod.case_measure(sp["outcomes"][0]) == "cases")
    except specmod.SpecError as e:
        chk("clean control: case_from published loads", False, str(e)[:200])

    # ---- 2. a count larger than its denominator (the reading stops) -------------------------------------------------
    d2 = os.path.join(out, "larger")
    os.makedirs(d2, exist_ok=True)
    with open(os.path.join(d2, "t.csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("region,n,N\nA,40,50\nB,61,60\nTotal,101,110\n")
    s2 = {"id": "TST-20261206-larger", "design": "areas", "purpose": "test", "level": "standard", "report_language": "en",
          "status": "final",
          "source": {"profile": "published_pdf_table", "dataset": "test", "extract_date": "2026-12-06", "legal_status": "test",
                     "licence": "MIT", "files": [{"path": "t.csv", "sha256": sha(os.path.join(d2, "t.csv"))}],
                     "measures": ["n", "N"]},
          "units": {"singular": "person", "plural": "persons"},
          "outcomes": [{"alias": "ns", "label": "Not treated", "case": "n", "case_from": "complement", "denominator": "N",
                        "direction": "A case is a person not treated. A higher share is worse.", "higher_is_worse": True,
                        "case_words": {"singular": "untreated person", "plural": "untreated persons"}}],
          "area": {"variable": "region", "label": "region", "plural": "regions", "margin": "Total",
                   "categories": [{"label": "A", "code": 1}, {"label": "B", "code": 2}]},
          "period": {"variable": "none", "label": "table", "plural": "tables", "periods": ["cross-section"], "pooled": True},
          "settings": {}, "sensitivity_extra": [], "design_constants": [], "figures": {}, "toolkit": {},
          "report": {"title": "test"}}
    try:
        build_strata.load_and_build(write_spec(s2, os.path.join(d2, "spec.yaml")))
        chk("PLANTED a count larger than its denominator: the reading stops", False, "read")
    except ingest.IngestError as e:
        chk("PLANTED a count larger than its denominator: the reading stops and names the row",
            "larger than its denominator" in str(e) and "region B" in str(e), str(e)[:300])

    # ---- 3. the synthetic long table with masked cells: complement equals the unfavourable count published --------------
    d3 = os.path.join(out, "long")
    os.makedirs(d3, exist_ok=True)
    rows = list(csv.DictReader(open(os.path.join(SYN, "data", "second_long.csv"), encoding="utf-8")))
    for r in rows:
        r["fav"] = r["cases"] if r["cases"] in ("X", "..") else str(int(r["total"]) - int(r["cases"]))
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader(); w.writerows(rows)
    with open(os.path.join(d3, "second_long_fav.csv"), "w", encoding="utf-8", newline="") as f:
        f.write(buf.getvalue())
    sa = copy.deepcopy(long0)
    sa["source"]["files"] = [{"path": os.path.join(d3, "second_long_fav.csv"), "sha256": sha(os.path.join(d3, "second_long_fav.csv"))}]
    sa["source"]["measures"] = ["cases", "total", "fav"]
    sb = copy.deepcopy(sa)
    sb["outcomes"][0].update(case="fav", case_from="complement")
    pa, pb = write_spec(sa, os.path.join(d3, "published.yaml")), write_spec(sb, os.path.join(d3, "complement.yaml"))
    spa, _, ra = build_strata.load_and_build(pa)
    spb, _, rb = build_strata.load_and_build(pb)
    chk("clean control (synthetic, masked): the build of the complement passes", not rb["stop"], "; ".join(rb["stop"]))
    chk("clean control (synthetic, masked): the stratum table of the complement equals the published unfavourable count",
        ra["tables"]["ev"] == rb["tables"]["ev"] and len(ra["tables"]["ev"]) == 84)
    chk("clean control (synthetic, masked): the stratum-period rows are equal, masked and not reported cells included",
        ra["stratum_period"] == rb["stratum_period"]
        and sum(r["status"] == "masked" for r in rb["stratum_period"]) == 16)
    chk("clean control (synthetic, masked): the published margins of the analysed case are equal",
        ra["margins"] == rb["margins"] and len(rb["margins"]) > 0)
    chk("clean control (synthetic, masked): the missing-data pattern and the masked units are equal",
        ra["pattern"] == rb["pattern"]
        and all(ra["checks"]["ev"][k] == rb["checks"]["ev"][k] for k in ("masked_n", "masked_cases", "N", "cases")))
    chk("clean control (synthetic, masked): the published total of the complement reconciles (analysed + masked)",
        rb["checks"]["ev"]["national_reconciliation_pass"] and
        rb["checks"]["ev"]["published_national_cases"] == ra["checks"]["ev"]["published_national_cases"])
    ta, la, _ = sensitivity.masking_tables(spa, ra, "ev", ["H2", "H3", "H4", "H5", "H6"])
    tb, lb, _ = sensitivity.masking_tables(spb, rb, "ev", ["H2", "H3", "H4", "H5", "H6"])
    chk("clean control (synthetic, masked): the tables of the masking handlings H2 to H6 are equal",
        all(ta[h] == tb[h] for h in ("H2", "H3", "H4", "H5", "H6")) and la == lb)

    # ---- 3b. the export of the statistical database (wide_xlsx, golden VT) and the stratum table (golden Malmö) ----------
    vt = yaml.safe_load(open(os.path.join(ROOT, "tests", "golden", "vt", "spec.yaml"), encoding="utf-8"))
    for f_ in vt["source"]["files"]:
        f_["path"] = os.path.join(ROOT, "tests", "golden", "vt", f_["path"])
    vtb = copy.deepcopy(vt)
    for o in vtb["outcomes"]:
        o.update(case="Antal med väntetid inom 90 dagar", case_from="complement")
    va = build_strata.load_and_build(write_spec(vt, os.path.join(out, "vt_published.yaml")))[2]
    vb = build_strata.load_and_build(write_spec(vtb, os.path.join(out, "vt_complement.yaml")))[2]
    chk("clean control (the export of Socialstyrelsen's statistical database, golden VT, masked cells): the total minus "
        "the waits within 90 days, with case_from complement, equals the published waits over 90 days in the stratum "
        "tables, the margins, the pattern and the reconciliation",
        not vb["stop"] and all(va["tables"][al] == vb["tables"][al] for al in va["tables"]) and va["margins"] == vb["margins"]
        and va["pattern"] == vb["pattern"]
        and all(va["checks"][al][k] == vb["checks"][al][k] for al in va["tables"]
                for k in ("N", "cases", "masked_n", "masked_cases", "national_reconciliation_pass")))
    ml = yaml.safe_load(open(os.path.join(ROOT, "tests", "golden", "malmo", "spec.yaml"), encoding="utf-8"))
    mrows = list(csv.DictReader(open(os.path.join(ROOT, "tests", "golden", "malmo", ml["source"]["files"][0]["path"]),
                                     encoding="utf-8-sig")))
    for r in mrows:
        r["noncases"] = str(int(r["n"]) - int(r["cases"]))
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=list(mrows[0]), lineterminator="\n")
    w.writeheader(); w.writerows(mrows)
    mp = os.path.join(out, "malmo_noncases.csv")
    with open(mp, "w", encoding="utf-8", newline="") as f:
        f.write(buf.getvalue())
    ml["source"]["files"] = [{"path": mp, "sha256": sha(mp)}]
    ml["source"]["measures"] = ["n", "cases", "noncases"]
    mlb = copy.deepcopy(ml)
    for o in mlb["outcomes"]:
        o.update(case="noncases", case_from="complement")
    xa = build_strata.load_and_build(write_spec(ml, os.path.join(out, "malmo_published.yaml")))[2]
    xb = build_strata.load_and_build(write_spec(mlb, os.path.join(out, "malmo_complement.yaml")))[2]
    chk("clean control (the stratum table, golden Malmö, margins built from the strata): n minus the non-cases, with "
        "case_from complement, equals the published cases",
        not xb["stop"] and all(xa["tables"][al] == xb["tables"][al] for al in xa["tables"]) and xa["margins"] == xb["margins"])

    # ---- 4. microdata: the complement equals the unfavourable value named ----------------------------------------------
    m0 = yaml.safe_load(open(os.path.join(SYN, "second_microdata.yaml"), encoding="utf-8"))
    m0["source"]["files"][0]["path"] = os.path.join(SYN, m0["source"]["files"][0]["path"])
    mb = copy.deepcopy(m0)
    mb["outcomes"][0]["case_from"] = "complement"
    mb["outcomes"][0]["microdata"]["case_values"] = ["0"]
    _, _, rma = build_strata.load_and_build(write_spec(m0, os.path.join(out, "micro_a.yaml")))
    _, _, rmb = build_strata.load_and_build(write_spec(mb, os.path.join(out, "micro_b.yaml")))
    key = lambda t: {k: (round(v, 9) if isinstance(v, float) else v) for k, v in t.items()}
    chk("clean control (microdata): the favourable value with case_from complement equals the unfavourable value named, "
        "survey-weight sums included",
        [key(t) for t in rma["tables"]["ph"]] == [key(t) for t in rmb["tables"]["ph"]] and not rmb["stop"])

    # ---- 5. the golden PDF specs through the reading and the build ------------------------------------------------------
    built = {}
    for nm, cpl in (("bmj_table2", True), ("bmj_table3", True), ("bmc_table5", False), ("bmc_table6", False)):
        work = os.path.join(out, nm)
        sp_ = layout_pdf(nm, work)
        spec, src, r = build_strata.load_and_build(sp_)
        al = spec["outcomes"][0]["alias"]
        csvrows = list(csv.DictReader(open(os.path.join(work, nm + ".csv"), encoding="utf-8")))
        tot = csvrows[-1]
        ok = (not r["stop"] and r["checks"][al]["national_reconciliation_pass"]
              and r["checks"][al]["N"] == int(tot["N"])
              and r["checks"][al]["cases"] == (int(tot["N"]) - int(tot["n"]) if cpl else int(tot["n"]))
              and sum(t["n"] - t["cases"] if cpl else t["cases"] for t in r["tables"][al]) == int(tot["n"]))
        chk(f"clean control: {nm} {'as no use of statins (the complement)' if cpl else 'as published'}: every row of the "
            f"stratum table and the printed total", ok, "; ".join(r["stop"]))
        built[nm] = (spec, r, work)
    spec, r, work = built["bmj_table2"]
    md = build_strata.data_report_md(spec, build_strata.data_report(spec, r))
    chk("the data report of a complement shows the published count, the denominator and the analysed case per row, and "
        "says that the analysed case is the complement of the published indicator",
        "| Published count (n) | Denominator (N) | Analysed case |" in md
        and "is the complement of the published indicator" in md and md.count("| Gotland |") >= 1)
    spec5, r5, _ = built["bmc_table5"]
    md5 = build_strata.data_report_md(spec5, build_strata.data_report(spec5, r5))
    chk("clean control: the data report of a published count has no section of the complement",
        "Analysed case |" not in md5 and "complement" not in md5)
    # v1.6.0 (task item 2.2; #9 g, G7, R10): the column of the national series that holds the complement
    head = "| Period | Published n | Complement of the published count | Analysed n | Analysed cases |"
    old_head = "| Period | Published n | Published cases | Analysed n | Analysed cases |"
    chk("2.2: with case_from complement the national series heads the complement 'Complement of the published count', and "
        "a published count keeps 'Published cases'", head in md and old_head not in md and old_head in md5
        and "Complement of the published count" not in md5)
    chk("2.2, planted: the heading of v1.5.0 for the complement is found", head not in md.replace(head, old_head))

    # ---- 6. requirement 5: the engine on BMJ Table 2, the published share and its complement ----------------------------
    sm, _ = run_engine.load_engine()
    run_engine.apply_settings(sm, spec["settings"])
    rows_c = sensitivity.as_read(spec, r["tables"]["nst"])
    rows_p = sensitivity.as_read(spec, [dict(t, cases=t["n"] - t["cases"]) for t in r["tables"]["nst"]])
    out_ = {}
    for lab, rr in (("complement", rows_c), ("published", rows_p)):
        area, sd, n, ev, p = sm.per_cell(rr, "nst")
        c = sm.coefficients(sm.decompose(area, n, p))
        ci = sm.bootstrap(area, sd, n, p)
        cl = sm.classify(n, p, threshold=float(ev.sum() / n.sum()))
        out_[lab] = dict(est=dict(VPC_ASD=c["VPC_ASD"], VPC_ASD_c=c["VPC_ASD_c"], AUC=sm.auc(n, p), AUC_s=sm.auc_std(n, p)),
                         ci={k: ci[k] for k in ("VPC_ASD", "VPC_ASD_c", "AUC", "AUC_s")},
                         flag=frozenset(i for i in range(len(p)) if p[i] >= cl["threshold"]))
    for k in ("VPC_ASD", "VPC_ASD_c", "AUC", "AUC_s"):
        e1, e2 = out_["complement"]["est"][k], out_["published"]["est"][k]
        (l1, h1), (l2, h2) = out_["complement"]["ci"][k], out_["published"]["ci"][k]
        chk(f"requirement 5, BMJ Table 2 with the pinned engine: {k} and its bootstrap interval are equal for the published "
            f"share and its complement", abs(e1 - e2) < 1e-12 and abs(l1 - l2) < 1e-12 and abs(h1 - h2) < 1e-12,
            f"{e1!r} {e2!r} ({l1!r}, {h1!r}) ({l2!r}, {h2!r})")
    chk("requirement 5: the groups flagged at the overall share in Question 6 depend on the direction",
        out_["complement"]["flag"] != out_["published"]["flag"])

    nfail = 0
    for name, ok, detail in res:
        print(("PASS " if ok else "FAIL ") + name + ("" if ok or not detail else f": {detail}"))
        nfail += not ok
    print(f"unit/test_complement: {len(res) - nfail} of {len(res)} checks passed (output in {out})")
    return 1 if nfail else 0


if __name__ == "__main__":
    sys.exit(main())
