"""
Synthetic tests (build prompt, step 3): known structure and second structure, each run end to end with
run_analysis.py from data made by tests/synthetic/make_synthetic.py (data/synthetic/, SHA-256 in the specs).

Known structure, 8 areas by 8 strata, 10,000 individuals per cell, cases drawn binomially (seed 2026). The tolerances
are set here, before the run:
  (a) known_equal     the same share, 0.20, in every cell: |coAUC* - 50| <= 1.5 and |coAUC - 50| <= 1.5 points, and
                      |VPC* of the A-SD strata, corrected| <= 0.1 points
  (b) known_additive  shares that are the sum of an area term and a stratum term: CMI <= 1.0%
  (c) known_modified  the additive table with modification placed in area A3, stratum 5 (+0.10) and area A6,
                      stratum 2 (-0.08): these two A-SD strata have the largest |stratum ARD modification component|,
                      with the sign placed, and stratum 5 has the largest mean squared component
Second structure:
  second_long         a long table with 7 areas, 3 dimensions, 4 quarters, masked cells and an area-quarter not
                      reported, level publication: the run passes every check, the build finds the masked cells and
                      the area-quarter, the national total reconciles, and H2 to H6, the bootstrap and random-effects
                      comparisons and the Stata kit are made
  second_long without its margins  the same table with every published margin removed (strata only, cells still
                      masked): the build stops with a message that names the question of the margins (B10), before
                      the masking handlings
  second_microdata    respondent records with missing outcomes, a record outside the spec and a survey weight: the
                      stratum table of the hub equals the table the records were drawn to, the records left out are
                      counted, and the weighted version is made
Run: python tests/synthetic/test_synthetic.py [--out <folder>]
"""
import argparse
import copy
import csv
import json
import os
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
import run_analysis  # noqa: E402
from hub import spec as specmod  # noqa: E402

DATA = os.path.join(ROOT, "data", "synthetic")
KNOWN = {"area": {"variable": "area", "label": "area", "plural": "areas", "margin": "All areas",
                  "categories": [{"label": f"A{i}", "code": i, "short": f"A{i}"} for i in range(1, 9)]},
         "sociodemographic": [
             {"variable": "sex", "name": "sex", "label": "sex", "margin": "All",
              "categories": [{"label": "Men", "text": "men"}, {"label": "Women", "text": "women"}]},
             {"variable": "age", "name": "age", "label": "age group", "margin": "All",
              "categories": [{"label": x, "display": x.replace("-", "–"), "text": "aged " + x.replace("-", "–")}
                             for x in ("18-34", "35-49", "50-64", "65+")]}],
         "period": {"variable": "year", "label": "year", "periods": ["2026"], "pooled": True},
         "settings": {"B": 200}, "masking": {"primary": "complete_case", "sensitivity": []}, "sensitivity_extra": [],
         "design_constants": [], "figures": {"examples": ["A1", "A4", "A8"]}, "units": {"singular": "person", "plural": "persons"},
         "outcomes": [{"alias": "kn", "label": "Known", "case": "cases", "denominator": "total",
                       "direction": "A case is a person with the outcome. A higher share is worse.", "higher_is_worse": True,
                       "case_words": {"singular": "case", "plural": "cases"}}],
         "report": {"title": "Known structure (synthetic)"}, "level": "standard", "report_language": "en", "toolkit": {}}


def known_spec(name, out):
    s = copy.deepcopy(KNOWN)
    path = os.path.join(DATA, f"{name}.csv")
    s.update(id=f"SYN-20261121-{name.replace('_', '-')}", purpose=f"Test of the hub on synthetic data of known structure ({name}).",
             source=dict(profile="long_table", dataset=f"Synthetic table {name}", url="https://github.com/Lund-University-Social-Epidemiology/smaihda-hub",
                         extract_date="2026-11-21", legal_status="Synthetic data made by the code of the repository", licence="MIT",
                         files=[dict(path=path, sha256=specmod.sha256_file(path))], measures=["cases", "total"]))
    p = os.path.join(out, f"{name}.yaml")
    with open(p, "w", encoding="utf-8") as f:
        yaml.safe_dump(s, f, sort_keys=False, allow_unicode=True)
    return p


def load(out, pid):
    with open(os.path.join(out, f"{pid}_results_locked.json"), encoding="utf-8") as f:
        return json.load(f)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="synthetic_")
    os.makedirs(out, exist_ok=True)
    res = []
    chk = lambda name, ok, d="": res.append((name, bool(ok), d))

    def run(spec_path, sub):
        o = os.path.join(out, sub)
        try:
            r = run_analysis.run(spec_path, o, pdf=False, skip_manifest=True)
            chk(f"{sub}: the run passes every check and builds the package", r["package"], "")
            return o
        except Exception as e:                                       # noqa: BLE001
            chk(f"{sub}: the run passes every check and builds the package", False, str(e)[:300])
            return None

    for name in ("known_equal", "known_additive", "known_modified"):
        sp = known_spec(name, out)
        o = run(sp, name)
        if not o:
            continue
        L = load(o, f"SYN-20261121-{name.replace('_', '-')}")
        S, A = L["scalars"], L["arrays"]
        v = lambda k: S[k]["value"]
        if name == "known_equal":
            chk("(a) coAUC* within 1.5 points of 50", abs(v("kn.AUC_s") - 50) <= 1.5, f"{v('kn.AUC_s'):.3f}")
            chk("(a) coAUC within 1.5 points of 50", abs(v("kn.AUC") - 50) <= 1.5, f"{v('kn.AUC'):.3f}")
            chk("(a) VPC* of the A-SD strata, corrected, within 0.1 points of 0", abs(v("kn.VPC_ASD_c")) <= 0.1, f"{v('kn.VPC_ASD_c'):.4f}")
        elif name == "known_additive":
            chk("(b) CMI at most 1.0%", v("kn.CMI") <= 1.0, f"{v('kn.CMI'):.3f}")
        else:
            top = sorted(A["cells"]["kn"], key=lambda c: -abs(c["gamma"]))[:2]
            got = {(c["cntry"], int(c["sd"]), c["gamma"] > 0) for c in top}
            chk("(c) the two largest |modification components| are the placed ones, with their signs",
                got == {("A3", 5, True), ("A6", 2, False)}, f"{sorted(got)}")
            chk("(c) stratum 5 has the largest mean squared modification component", int(v("kn.d.gamma_msq_top_sd")) == 5,
                f"{v('kn.d.gamma_msq_top_sd')}")
    # second structure, long table
    o = run(os.path.join(HERE, "second_long.yaml"), "second_long")
    if o:
        pid = "SYN-20261121-second-long"
        with open(os.path.join(o, f"{pid}_data_report.json"), encoding="utf-8") as f:
            c = json.load(f)["checks"]["ev"]
        chk("second_long: 16 stratum-quarters masked", c["stratum_periods_masked"] == 16, f"{c['stratum_periods_masked']}")
        chk("second_long: 1 area-quarter not reported (Area E, 2026-Q2)",
            c["area_periods_nonreported_list"] == [["Area E", "2026-Q2"]], f"{c['area_periods_nonreported_list']}")
        chk("second_long: published total = analysed + masked", c["national_reconciliation_pass"])
        L = load(o, pid)
        tags = sorted({r["tag"] for r in L["arrays"]["sensitivity"]})
        chk("second_long: the sensitivity versions H1 to H6", tags == ["H1", "H2", "H3", "H4", "H5", "H6"], f"{tags}")
        chk("second_long: the bootstrap comparison (level publication)", bool(L["arrays"].get("bootstrap")))
        chk("second_long: the random-effects comparison (level publication)", "ev.re.strata.tau2" in L["scalars"])
        chk("second_long: the Stata kit", os.path.isdir(os.path.join(o, f"{pid}_stata_kit")))
    # second structure, long table without its published margins (B10)
    rows = list(csv.DictReader(open(os.path.join(DATA, "second_long.csv"), encoding="utf-8")))
    keep = [r for r in rows if "All" not in (r["sex"], r["age"], r["education"]) and r["area"] != "All areas"]
    nm = os.path.join(out, "second_long_nomargins.csv")
    with open(nm, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(keep)
    with open(os.path.join(HERE, "second_long.yaml"), encoding="utf-8") as f:
        sp = yaml.safe_load(f)
    sp["source"]["files"] = [dict(path=nm, sha256=specmod.sha256_file(nm))]
    sp["level"] = "standard"
    nm_spec = os.path.join(out, "second_long_nomargins.yaml")
    with open(nm_spec, "w", encoding="utf-8") as f:
        yaml.safe_dump(sp, f, sort_keys=False, allow_unicode=True)
    try:
        run_analysis.run(nm_spec, os.path.join(out, "second_long_nomargins"), pdf=False, package=False, skip_manifest=True)
        chk("second_long without its margins: the build stops with the question of the margins", False, "it ran")
    except Exception as e:                                       # noqa: BLE001
        chk("second_long without its margins: the build stops with the question of the margins",
            "publishes no area total" in str(e) and "Question for the user: does the source publish these margins" in str(e),
            str(e)[:200])
    # second structure, microdata
    o = run(os.path.join(HERE, "second_microdata.yaml"), "second_microdata")
    if o:
        pid = "SYN-20261121-second-micro"
        with open(os.path.join(DATA, "second_microdata_table.csv"), encoding="utf-8") as f:
            want = {(r["region"], r["sex"], r["agegroup"]): (int(r["n"]), int(r["cases"])) for r in csv.DictReader(f)}
        sp = specmod.load(os.path.join(HERE, "second_microdata.yaml"))
        names = {c["code"]: c["label"] for c in sp["area"]["categories"]}
        with open(os.path.join(o, f"{pid}_stratum_table_ph.csv"), encoding="utf-8") as f:
            got = {(r["area_label"], r["sex"], r["age4"]): (int(r["n"]), int(r["cases"])) for r in csv.DictReader(f)}
        chk("second_microdata: the stratum table equals the table the records were drawn to", got == want,
            f"{len(got)} and {len(want)} strata, {sum(got.get(k) != v for k, v in want.items())} differ")
        with open(os.path.join(o, f"{pid}_data_report.json"), encoding="utf-8") as f:
            ex = json.load(f)["checks"]["records_excluded"]
        chk("second_microdata: the record outside the spec and the missing outcomes are left out and counted",
            ex.get("area not in the spec") == 1 and ex.get("ph: outcome missing or not valid", 0) > 0, f"{ex}")
        L = load(o, pid)
        chk("second_microdata: the weighted version", any(r["tag"] == "w" for r in L["arrays"]["sensitivity"]))
    n_ok = sum(ok for _, ok, _ in res)
    for name, ok, d in res:
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + d if d else ''}")
    print(f"synthetic/test_synthetic: {n_ok} of {len(res)} checks passed (output in {out})")
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
